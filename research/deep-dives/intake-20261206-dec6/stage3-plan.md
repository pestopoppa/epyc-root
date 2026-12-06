# Dec 5 and Dec 6, 2026 Morning Briefs — Combined Stage-3 Action Plan (awaiting approval)

**Status:** proposed. Nothing in `handoffs/`, any index file or `progress/` has been written. Stage 4 starts only after approval, as one filing for both intakes.
**Scope:** the Dec 6 intake (intake-3574 to 3627) and the Dec 5 intake (intake-3513 to 3573). The Dec 5 session handed its unfinished Stage 3 to this session; its full plan was read from transport commit `0dc73de2` (both file checksums match), audited, and folded in here. That transport branch is not to be merged.
**Lane head read:** `epyc-root@5d731fe8a29e` (branch `intake/20261206-dec6-brief`). It already contains the Dec 5 Stages 1 and 2 (`c9c880b9`). The inference fork, the orchestrator and `epyc-inference-research` are not in this cloud container, so statements about their code come from handoffs, progress logs and the dive write-ups.
**Hardware lens:** AMD Instinct MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, 64 GB HBM2e, no FP8/FP4) and the Zen 5 EPYC 9655 host (96 cores, AVX-512 with VNNI, NPS4). "CUDA only" or "not supported upstream" was never used as a reason to decline.
**Holds respected:** `op-ak-hold` (no AutoKernel search loop is launched), `vidya-belief-quarantine`, `autopilot-loop-hold`.
**Operator decisions already made (Dec 5 review):** D1 to D4, listed under the Dec 5 audit. They are applied, not reopened.

## Totals

- **Boxes:** 43 (26 from Dec 6, 17 from Dec 5 including the D4 box), all under existing tracks of existing handoffs. No new handoff and no new index row.
- **Packets:** 19 immediate, 18 monitors, 9 knowledge closures. Dec 6 packets keep their numbers (P1 to P14, M1 to M10, K1 to K6). Dec 5 packets were renumbered to avoid collisions: its P1 to P5 are P15 to P19 here, M1 to M8 are M11 to M18, K1 to K3 are K7 to K9.
- **Ledger rows:** 103 from Dec 6 and 84 from Dec 5 (its 83 plus one for decision D4), each mapped in the table at the end.
- **Entries:** 115 get a disposition at Stage 4 (54 from Dec 6, 61 from Dec 5).

## Audit of the Dec 5 plan

I checked the Dec 5 plan before folding it in. It is sound and I kept its structure; I changed box wording in the places listed below.

**Checked and confirmed:**

- **Validator:** its plan passes `validate_intake.sh --plan-file` here against a stage-3 copy of the Dec 5 session, with no new errors against the baseline.
- **Steering:** its 21 steering rows match the committed Dec 5 session word for word.
- **Paths and IDs:** every `inputs` path exists, all four tracks exist, the six existing boxes it refers to exist, and none of its 17 box IDs is in use.
- **Dashboard drift:** `data/serving_scoreboard.json` has 8 levers and 6 eras and `catalog.json` has 28 and 12, and the exporter passes the scoreboard's levers straight through. The hold on running the export is justified.
- **Cost projection for Qwen4 adapters:** 5.76 tok/s per slot at 32K with 8 slots is 46.1 tok/s (`progress/2026-12/2026-12-04-antigravity-s1-gpu.md:378`); 0.88 to 1.74 million output tokens per step then gives 5.3 to 10.5 hours per step and 27 to 52 days for 120 steps. The 113.65 GB base size and the 201.9 tok/s figure at 1K are in the same log.
- **Mark-writer defect:** `write_anchor_marks` is at the cited lines, and I hit the same defect independently on five Dec 4 entries.
- **Unverified entries:** intake-3519, 3529, 3532, 3535 and 3536 are named only in dispositions; no number from them is used.
- **Spot checks of cited figures** against the Dec 5 entries and dive write-ups (LFM3 +10.7 ± 6.7 pp, the MLX pilot's +17.01 pp on 150 tasks, the split-KV line `ops.cpp:14105`, the CPU verify sampler at `server-context.cpp:2877`, the Figure 3 schematic) all matched.

**Changed in this plan:**

- **Publish gate (6 boxes):** six of its seven inference boxes would have been refused later by the row-publish lint, because they state no stop rule or no model or build identity. I added a stop rule (and identity where missing) to each done-when, taken from the box's own brief. The same lint also made me move the Dec 6 stop rules into the done-when, since `handoff_box.py add` cannot write a separate stop-rule line.
- **Brief paths (11 boxes):** eleven `--where` entries carried a parenthetical suffix such as "(experimental branch)" or "(read-only)". The brief parser takes plain `repo:path` only, so I removed the suffixes on all eleven, not just the two the Dec 5 review named.
- **Correction 1 (2 boxes):** `QWEN4-MTP-EHPROJ-PR33702-PORT-1` and `CPU-FA-SPLITKV-NTH-INVARIANT-1` now say the work goes on a lane branch cut from `champion/llama-cpp` and enters the candidate only by a merge. That rule is not in this checkout; I applied it on the Dec 5 session's word.
- **D3:** the go rule (at least +10 pp and a paired-CI lower bound of at least +5 pp on 150 held-out tasks) is written into the pilot's done-when.
- **D4:** `HARNESS-ADAPTER-QWEN4-OWN-RL-EXPLORE-1` is added with its own ledger row (`D5-OP-D4`), gated on the pilot.
- **D1 and correction 2** are Stage-4 steps (see "Stage 4").

**Not changed, for you to judge:**

- **D3 arithmetic.** With 150 paired tasks the 95% interval is about ±8 pp wide on each side (the MLX pilot's was +8.8 to +25.0 around +17.0). A lower bound of +5 pp therefore needs an observed gain of about +13 pp, so the +10 pp clause will rarely be the binding one.
- **Three boxes are tagged non-inference but their done-when needs a model or device run:** `CPU-FA-SPLITKV-NTH-INVARIANT-1` (logits hashes and an ABBA speed check), `QWEN4-HC-CHAIN-FUSION-SIZING-1` (a microbenchmark on the MI210) and `QWEN4-MTP-EHPROJ-PR33702-PORT-1` (prefill recorded on the MI210 and CPU). I left the tags as the Dec 5 plan had them; say if you want them changed to inference.
- **Task pool for the pilot.** The pilot needs 30 training tasks and 150 held-out tasks from the orchestrator harness; the plan does not say which suite supplies them.
- **MMA-Sim environment.** The box needs a ROCm PyTorch wheel of version 2.9 or later while the host runs ROCm 6.2. Its stop rule now covers the case where no wheel can drive the device.
- **Box length.** Several Dec 5 boxes are one very long sentence with many clauses. They pass the lint; I did not split them.
- **Entry dispositions.** 14 Dec 5 entries are marked integrated, monitor or knowledge-only without a ledger row of their own (they are cited inside boxes or packets of other entries). That is consistent with how the plan routes them.

## Cross-reference between the two intakes

Reading the Dec 5 results against today's sources changed some of my Dec 6 reasoning, and today's sources bear on some Dec 5 boxes.

**Dec 5 findings that changed Dec 6 items:**

- **MTP hidden-norm fix (P9).** The Dec 5 dive found that the fork lacks upstream PR 33702 on every branch. Today's patch (PR 33778, commit 0a069810) edits the same function, `graph_mtp` in `qwen4exp.cpp`. So the fix is certainly absent, and it has to be cherry-picked on top of the port. `QWEN4-MTP-HNORM-AB-1` is now gated on `QWEN4-MTP-EHPROJ-PR33702-PORT-1`.
- **Draft-head cost (P8).** The Dec 5 dive showed that served verify sampling runs on the CPU, with a full-vocabulary logits copy to the host each step. My lm_head share measurement would have missed that cost. `MTP-LMHEAD-SHARE-1` and `SPEC-VERIFY-CPU-SAMPLER-TIMING-1` now come from one instrumented run with lm_head, logits copy and sampler as separate lines.
- **CPU byte test (P7).** The Dec 5 code reading places the thread-count dependence in flash-attention split-KV, not in the Q8_0 dot product. In my test the batch-width axis (the claim of llm.asm PR 137) is the new part and the thread axis is a control; it goes in the same test file as the Dec 5 vec_dot variant test.
- **Keep-gate numerics (P10).** The Dec 5 plan adds numeric classes per op leg (exact integer, matched-order FMA chain, flush-to-zero multiply-add). My per-element error bound only makes sense on the two inexact classes, so `AKX-NUMERIC-TIER-ELEMENT-BOUND-1` is now gated on `AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1`. My hidden-case generator takes the Dec 5 trigger shapes as seeds, and my mutation table is run before and after the Dec 5 canaries land.
- **Denormal rule (P10).** My `AKX-FTZ-DENORMAL-RULE-1` is the authoring rule (never carry data as fp16 denormals). The Dec 5 boxes supply the gate-side class and the measured device behavior. They are complementary; I kept all three and cross-cited them.
- **KV scorer replay (P13).** The Dec 5 attention-routing monitor (M13) waits for one learned-prior arm after the pool screen. GateSight is such an arm, so P13 satisfies that trigger; M13 keeps only the Ark code and head-ablation triggers.
- **N-gram table (P14, M9).** Dec 5 leaves open whether Qwen4's table stays on the host or moves to HBM, pending the ablation in the bring-up box. My overlay probe is gated on the same box and builds for whichever location wins. My hugepage warm-up monitor (M9) and the Dec 5 host-prefetch monitor (M16) have the same trigger.
- **Octave port (M1).** Dec 5 found that TRL's async trainer needs vLLM with NCCL and a second GPU, and that vLLM has no path on this device. That supports keeping the Octave port a monitor. If MMA-Sim is adopted as a CPU oracle, the flush-aware part of a port could be modelled on the CPU first.

**Dec 6 findings that bear on Dec 5 boxes:**

- **Verify-attention flush probe (P18).** Today's PyTorch note documents independently that MI200 fp16 and bf16 dot and MFMA instructions flush denormals. That raises the prior that the softmax-tail bias is real. I added the Dec 6 dive as an input to `FA-VERIFY-P-TAIL-FTZ-PROBE-1`.
- **Harness-adapter pilot (P15).** Today's harness study found that one sampler setting (temperature 0.2) caused most hangs, and the official Qwen4 card recommends temperature 1.0 with min_p 0. The pilot holds sampler and harness properties fixed across arms, and the D4 projection takes its sampler from `HARNESS-QWEN4-SAMPLER-AB-1` and its 32K rollout rate from `SPEC-NP-ONOFF-CURVE-1`.
- **Paired readouts.** The Dec 6 test-time-compute receipt (P11) defines paired per-item fields and an exact paired test. The pilot's 150-task readout can reuse those fields.
- **Top-r expert probe (P19).** The SAGE-EXL3 fixture (P5) now also lists K per expert tensor. If the packs give routed experts different bit widths, that is a ready-made prior for `MOE-TOPR-CORRECTION-KLD-PROBE-1`.
- **Public versus hidden tests.** The Dec 5 code-judge monitor (gains only on public-pass subsets) and today's CANN result (hidden scores below public ones) point the same way; both support `AKX-HIDDEN-CASES-1`.

**No conflict found:** the two intakes do not make opposing claims about the same source. The zero-gap launch result from Dec 5 is consistent with my reading that the cost in P2 is graph rebuilds, not launch gaps.

## What was ingested

- **Dec 6:** 54 new entries, intake-3574 to 3627 (31 from the brief, 23 surfaced by dives over four waves). 49 are dive-verified; five stay unverified by design (two inline posts, three low-relevance items). 3 re-encounters.
- **Dec 5:** 61 entries, intake-3513 to 3573, 56 dive-verified with 501 anchors, 19 dive write-ups. Committed by the Dec 5 session before the handover.
- Dive write-ups: `research/deep-dives/intake-20261206-dec6/README.md` (Dec 6) and `research/deep-dives/intake-20261205-dec5/README.md` (Dec 5).

## Subagents and verification (Dec 6 work)

| Model | Count | Role |
|---|---:|---|
| sonnet | 23 | Stage-2 dives: 13 in wave 1, 5 in wave 2, 4 in wave 3, 1 in wave 4 |
| opus | 1 | Stage-2 wave-1 dive (Octave KV kernels) |
| haiku | 4 | Per-claim second reader over the 357 wave-1 anchors |
| main thread | 1 | Stage 1, merges, grounding, the Dec 5 audit, this plan |

- **Second reader (wave 1, 357 anchors):** 30 yes, 290 partial, 37 no. None of the 37 was a contradiction, but the quotes did not carry their claims, so all 37 anchors were dropped and 5 better quotes added. Waves 2 to 4 (about 290 anchors) passed the exact-substring gate but had no second reader.
- **Anchor store:** the source bytes behind the Dec 6 marks exist only in this container; on the host the marks will read as source-unavailable until the sources are fetched again.
- **Not done:** adversarial web searches were not run for intake-3574, 3592, 3593 and 3611. GitHub web and API are blocked here, so the PR text of three llama.cpp PRs and vLLM PR 59774 was not read; only commits and files were.
- **Validator baseline:** `validate_intake.sh` exits non-zero at the lane head in this container with 898 errors, all cross-references to chapter files in a sibling repository. The gate is "no new errors against that baseline"; this plan meets it.
- **The Dec 5 audit was done by the main thread**, with scripts for the mechanical checks. It had no independent second reader.

## Dec 6: findings that change the brief's framing

- **Item 1 (PR 33448):** the merged change is gfx906-only. gfx90a is caught earlier by the CDNA branch with its own table, and shares the GCN parameters that drop to one warp at widths 5 to 8. The two routes quantize activations differently, so a route flip is a numerics change and needs a KLD re-gate; the brief's "KLD gates unaffected" does not hold.
- **Item 2 (Octave):** the MI300 decode kernel carries V codes as fp16 denormals. gfx90a flushes fp16 denormals in MFMA, so that path would silently zero V. The prefill form (1024+b) is safe. The PR ships no real-K/V quality script; its tests use random data.
- **Item 3 (SAGE-EXL3):** the cards do not state the dataset or token count behind the KLD figures, and the comparison chart is not in any fetched source, so 0.029 and 0.058 cannot serve as a gate.
- **Item 4 (exl3-fast-quant):** the off-by-one is real but was fixed upstream on 2026-09-12 (v1.5.0); the community note is largely right, and the speedups are against the old kernel.
- **Item 6 (Perence):** "T=0.2" is the output sampling temperature, not a drafter setting. The lane already runs decode inside HIP graphs.
- **Items 7 and 8:** the tqLLM card numbers are not in its repository. The Basalt Qwen4 numbers are in its docs. Both use a trimmed draft head; Basalt adds per-request context rows.
- **Item 13:** QuantForge's "-41%" is a mean-damage metric, not perplexity. CHALICE's ablation baseline differs from its main table.
- **Item 14 (PR 33778):** the norm sits in front of every draft step, so depth 1 can change too; the commit message claims a gain only for self-fed steps.
- **Item 16:** the rebuttal reproduces exactly from its 950 traces (368 vs 368, 22 gained, 22 lost, about 2x slower).
- **Item 17 (Mubit):** the patch includes four dense deltas on layers 36 to 39, so the 100% recall is not table-only.
- **Item 19:** the official Qwen4 card recommends temperature 1.0 with min_p 0, which contradicts the post's min_p advice.
- **Item 20 (KV2):** it evicts by masking only and is dense-only; it would break at the first recurrent layer of our hybrids. Its dive surfaced GateSight, which targets hybrids and ships estimators for the 27B.
- **Item 21 (JS2):** the released code has no profiler; its threshold is a manual integer (default 64).
- **Item 22:** nothing below concurrency 64 is measured for DStreamer, and the lane's draft cache is small (2,048-token window), so its premise is weak here.

## Dec 5: answers to the operator's two questions

Carried over from the Dec 5 plan (packet numbers updated).

#### Note 12: should epyc-root build harness adapters in-house?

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

**What gets filed (packet P15):**
1. Audit the published adapter artifacts (sizes, bases, LoRA configs) to feed the existing offline merge-and-evaluate path.
2. A preflight that measures the logprob drift between llama.cpp on the CPU and PyTorch on the MI210, and the time to swap adapters, before any training step.
3. A synchronous GRPO pilot with screened tasks and temperature-only sampling, read out on 150 paired held-out tasks.

#### Note 1: how to use the vLLM PDL Figure 3 on the kernel dashboard

**Recommendation: reuse only Figure 3's look.** Draw our own before/after kernel strip from *measured* per-kernel start and duration, with n, a kernel count and the saved time. **Draw no launch-gap or prologue bars.** First fix the exporter drift that would drop 20 of 28 levers (packet P16).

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

## Work packets

| Packet | Action | Owner | Posture | Boxes |
|---|---|---|---|---|
| P1 | Per-type MMVQ/MMQ verify-width crossover on gfx90a | `handoffs/active/kernel-champion-and-promotion.md` | cheap-screen-now | HIP-MMVQ-MMQ-GFX90A-CROSSOVER-1 |
| P2 | HIP graph reuse across slot-count changes: tail probe, then keyed-cache design | `handoffs/active/kernel-champion-and-promotion.md` | cheap-screen-now | HIP-GRAPH-REUSE-TAIL-PROBE-1, HIP-GRAPH-SLOTMODE-KEY-DESIGN-1 |
| P3 | Speculation on/off curve against np | `handoffs/active/speculative-decoding.md` | cheap-screen-now | SPEC-NP-ONOFF-CURVE-1 |
| P4 | KV cost share receipt and offline Octave quality check | `handoffs/active/kv-cache-program.md` | cheap-screen-now | KV-ATTN-SHARE-RECEIPT-1, KV-OCTAVE-OFFLINE-QUALITY-1 |
| P5 | SAGE-EXL3 mixed-K fixture from public pack headers | `handoffs/active/quantization-and-low-bit.md` | primitive-now | EXL3-SAGE-KHIST-FIXTURE-1 |
| P6 | GGUF recipe search: layer-error proxy and one-tensor Hessian scale refit | `handoffs/active/quantization-and-low-bit.md` | cheap-screen-now | GGUF-RECIPE-LAYER-PROXY-1, Q4K-HESSIAN-SCALE-REFIT-PROBE-1 |
| P7 | CPU Q8_0 batch- and thread-invariance byte test | `handoffs/active/cpu-decode-roofline-program.md` | primitive-now | CPU-Q8-BATCH-THREAD-BYTE-EXACT-1 |
| P8 | MTP draft head: lm_head share, then context rows for the 32k sub-head | `handoffs/active/speculative-decoding.md` | cheap-screen-now | MTP-LMHEAD-SHARE-1, MTP-DRAFTVOCAB-CTXROWS-AB-1 |
| P9 | Qwen4 MTP hidden-norm fix: presence check and paired acceptance A/B | `handoffs/active/model-evaluation-queue.md` | cheap-screen-now | QWEN4-MTP-HNORM-AB-1 |
| P10 | AutoKernel keep-gate hardening against reward hacking and weak oracles | `handoffs/active/autokernel-akx-program.md` | primitive-now | AKX-TASK-ACCEPTANCE-FILE-1, AKX-ARTIFACT-BYTE-PIN-1, AKX-DISPATCH-ALLOWLIST-SCAN-1, AKX-HIDDEN-CASES-1, AKX-ADDR-ROTATION-TIMING-1, AKX-MUTATION-KILL-TABLE-1, AKX-FTZ-DENORMAL-RULE-1, AKX-NUMERIC-TIER-ELEMENT-BOUND-1 |
| P11 | Test-time-compute adoption receipt | `handoffs/active/eval-tower-program.md` | primitive-now | EV-TTC-ADOPTION-RECEIPT-1 |
| P12 | Qwen4 slot sampler and harness-property A/B | `handoffs/active/harness-program.md` | cheap-screen-now | HARNESS-QWEN4-SAMPLER-AB-1, HARNESS-QWEN4-PROPERTY-ARMS-1 |
| P13 | Recurrent-aware KV scorer replay on the hybrid 27B | `handoffs/active/long-context-program.md` | cheap-screen-now | KVC-GDN-SCORER-REPLAY-1 |
| P14 | Qwen4 n-gram table patch overlay: general-ability check | `handoffs/active/memory-program.md` | cheap-screen-now | MEM-QWEN4-PLE-OVERLAY-PROBE-1 |
| P15 | Harness adapters (note 12): adopt-first audit, pilot preflight, synchronous local pilot | `handoffs/active/harness-program.md` | immediate | HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1, HARNESS-ADAPTER-PILOT-PREFLIGHT-1, HARNESS-ADAPTER-LOCAL-PILOT-1, HARNESS-ADAPTER-QWEN4-OWN-RL-EXPLORE-1 |
| P16 | Dashboard Figure-3 strip (note 1): exporter drift fix, trace receipts, measured chain_timeline | `handoffs/active/engineering-hygiene-backlog.md` | immediate | AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1, AMD-AI-LAB-TRACE-RECEIPTS-1, AMD-AI-LAB-CHAIN-TIMELINE-1 |
| P17 | Research-intake validator defect: anchor-mark orphan lines + regression test | `handoffs/active/engineering-hygiene-backlog.md` | immediate | INTAKE-ANCHOR-MARK-ORPHAN-FIX-1 |
| P18 | Determinism and numerics receipts on both devices (CPU logit hash, CPU split-KV, AK numeric classes, MMA-Sim, verify-attention FTZ) | `handoffs/active/cpu-decode-roofline-program.md` | immediate | CPU-LOGIT-HASH-DETERMINISM-PROBE-1, CPU-FA-SPLITKV-NTH-INVARIANT-1, AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1, MMASIM-CDNA2-MI210-EQUIV-1, FA-VERIFY-P-TAIL-FTZ-PROBE-1 |
| P19 | Qwen4 / MoE decode-path items from the dives (PR #33702 port, CPU verify-sampler timing, hyper-connection fusion sizing, top-r KLD probe) | `handoffs/active/model-evaluation-queue.md` | immediate | QWEN4-HC-CHAIN-FUSION-SIZING-1, QWEN4-MTP-EHPROJ-PR33702-PORT-1, SPEC-VERIFY-CPU-SAMPLER-TIMING-1, MOE-TOPR-CORRECTION-KLD-PROBE-1 |
| M1 | Octave KV port to gfx90a and Zen 5; multi-slot row-invariance check | `handoffs/active/kv-cache-program.md` | monitor | none |
| M2 | EXL3 quantizer port, SAGE KLD re-measure, FP4 scale-search and proxy-search follow-ups | `handoffs/active/quantization-and-low-bit.md` | monitor | none |
| M3 | Drafter and loop follow-ups: looped port, drafter precision, copy-draft diagnostic, Spancast, DStreamer recipe, d2t producer | `handoffs/active/speculative-decoding.md` | monitor | none |
| M4 | AutoKernel scoring compute term and declared-versus-observed profile signature | `handoffs/active/autokernel-akx-program.md` | monitor | none |
| M5 | Harness board re-runs and sampler disclosures | `handoffs/active/harness-program.md` | monitor | none |
| M6 | Mubit fact set, table-only patch and recall check with same-relation controls | `handoffs/active/memory-program.md` | monitor | none |
| M7 | Remaining-step-aware queue ordering | `handoffs/active/routing-program.md` | monitor | none |
| M8 | Decayed swap-round expert placement as a replay arm | `handoffs/active/deepseek-v41-flash-evaluation.md` | monitor | none |
| M9 | Hugepage warm-up of the host n-gram table; llm.asm compile as reference | `handoffs/active/cpu-decode-roofline-program.md` | monitor | none |
| M10 | KV scorer follow-ups: dense KV2 replay, fused GateSight extraction, Qwen4 estimator | `handoffs/active/long-context-program.md` | monitor | none |
| M11 | Harness-adapter ecosystem triggers (Qwen4 adapter evals, async sync contract, allocation, full-weight sync) | `handoffs/active/harness-program.md` | monitor | none |
| M12 | MoE hybrid MI210+EPYC expert-correction follow-ons | `handoffs/active/cpu-decode-roofline-program.md` | monitor | none |
| M13 | Attention routing / head-importance probes for KV compaction (Ark, retrieval-aware distillation, G&A heads) | `handoffs/active/long-context-program.md` | monitor | none |
| M14 | Kernel launch and verifier-tooling triggers (GPU exact sampler, cooperative launch, ROCm upgrade, AMDGCN checkers, VNNI follow-up) | `handoffs/active/kernel-champion-and-promotion.md` | monitor | none |
| M15 | Experiential-memory credit assignment (NoteTaker advantage replay, Notes to Self) | `handoffs/active/memory-program.md` | monitor | none |
| M16 | Qwen4 PLE host prefetch and Fujitsu PHOTON watch | `handoffs/active/model-evaluation-queue.md` | monitor | none |
| M17 | Code-judge selection probe (filter before judging) | `handoffs/active/eval-tower-program.md` | monitor | none |
| M18 | Constellation closed-form audio bridge probe | `handoffs/active/speech-and-multimodal.md` | monitor | none |
| K1 | Quantization knowledge: EXL3 upstream version rule, twin-control result, SOAR as control arm | `handoffs/active/quantization-and-low-bit.md` | knowledge-only | none |
| K2 | AutoKernel knowledge: guarded fast path pattern, score-above-bound rule already covered | `handoffs/active/autokernel-akx-program.md` | knowledge-only | none |
| K3 | Kernel knowledge: recurrent-state sizing and Perence fusion claims against Wave 31 | `handoffs/active/kernel-champion-and-promotion.md` | knowledge-only | none |
| K4 | Model-queue knowledge: per-file smoke gate pattern, d2t carry at next sync, MTP acceptance cross-check | `handoffs/active/model-evaluation-queue.md` | knowledge-only | none |
| K5 | Serving-benchmark knowledge: three-fixture reporting | `handoffs/active/speculative-decoding.md` | knowledge-only | none |
| K6 | Long-context knowledge: KV2 evicts by masking only | `handoffs/active/long-context-program.md` | knowledge-only | none |
| K7 | Harness/RL knowledge records (adapter cost anchors, trainer decision, drift logging, bottleneck diagnostics, RL determinism cost) | `handoffs/active/harness-program.md` | knowledge-only | none |
| K8 | Kernel/numerics knowledge records (PDL answer, MFMA rounding classes, MIOpen flags, i8 legs, A5 dot, ea7512b, IQ2 LDS cost) | `handoffs/active/kernel-champion-and-promotion.md` | knowledge-only | none |
| K9 | Model/architecture knowledge records (no IQ2-resident correction for A3B/DS41, Raven, Hybrid-Recast, PHOTON metric caveat, HAM, NoteTaker cost, all-HBM PLE already boxed) | `handoffs/active/model-evaluation-queue.md` | knowledge-only | none |

### Order and concurrency

- **First in Stage 4:** the mark-writer fix (P17), because every later index write depends on it.
- **Urgent on the host:** `AMD-AI-LAB-TRACE-RECEIPTS-1` (P16), before scratch cleanup deletes the traces. Nobody runs the website export until `AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1` lands.
- **Cheap and deciding:** P4 share receipt, P8 with the P19 sampler timing (one run), P2 tail probe, P11, P7 with the P18 logit-hash probe, P5, the P15 artifact audit and preflight.
- **Gates inside this plan:** the Octave quality check after the share receipt; the context-rows A/B after the lm_head share; the graph-key design after the tail probe; two AutoKernel boxes after the acceptance file; the element bound after the numeric classes; the hidden-norm A/B after the PR 33702 port; the split-KV fix after the logit-hash probe; the pilot after the preflight; the D4 box after the pilot; the dashboard strip after the drift fix and the trace receipts.
- **Gated on existing boxes:** P12 and P14 on Qwen4 bring-up; P13 and P6 on EA-POOL-SCREEN and GGUF-RECIPE-REFTRACES; the harness property arms on UFH-CLIENT-SPIKE-1.
- **Device use:** boxes that need the MI210 run one at a time under the usual region lock; the non-inference boxes can run in parallel.

## Dec 6 packets in detail (P1 to P14)

### P1: Per-type MMVQ/MMQ verify-width crossover on gfx90a

`handoffs/active/kernel-champion-and-promotion.md` · `## Track: autokernel-champion-aggregate` · posture `cheap-screen-now`

- **Project decision:** Verify-batch throughput for DFlash2 and MTP at np=4/8 on the MI210, and a measured gfx90a table for a possible upstream CDNA2 line (INF-88).
- **Implementation read:** handoffs/active/quantization-and-low-bit.md:L25,L100-L108; handoffs/completed/rocm-kernel-authoring.md:L353 @ 5d731fe; upstream ggml-cuda/mmvq.cu at fda623ac (read in dive d01)
- **Gap:** The fork routes ne11>=5 to MMQ for some types with mixed results and one launch per arm; the per-type sweep (EXL3-LB1c) was retired with the search loops; the nwarps box closed negative. No per-type crossover table exists for gfx90a, and upstream's new table covers gfx906 only.
- **Smallest useful step:** One forced-route sweep per type and width, then an end-to-end verify check and a KLD re-gate for flipped routes.
- **Expected direction:** Faster verify batches where MMQ wins; unchanged output quality is required because the two routes quantize activations differently.
- **Conditions:** Implementation: env-only switch on a lane branch cut from `champion/llama-cpp`. Probe: targeted paired A/B on a quiet MI210, permitted under op-ak-hold (no loop launch). Activation: any route change goes through the champion fold gates; an upstream PR needs the operator (INF-88 rules).
- **Rigor:** Frozen input: the GGUF files and commit SHAs named in the box. Baseline: Super-Champion 97163a1a5 routing. Per-item output: per type x width x route timings and test-backend-ops logs in the receipt. Holdout: the end-to-end np=4/8 leg and the KLD run are separate from the kernel sweep that picks the cut. Denominator: every type x width cell reported, failed runs listed. Decision rule: flip only at >= +3% and > 2x spread with KLD not worse.
- **Ledger rows:** D6-3574-00

```text
- [ ] **HIP-MMVQ-MMQ-GFX90A-CROSSOVER-1** [inference] Measure the per-type MMVQ-versus-MMQ crossover on MI210 gfx90a for Q8_0, IQ4_XS and Q4_K at verify widths ne11 = 2..8 with a temporary forced-route switch on the Super-Champion branch (97163a1a5) and on a clean upstream build at or after fda623ac, then confirm end to end at T=4 verify with np=4 and np=8 and re-run the KLD gate on any flipped route.
      · done when: a JSON receipt holds forced-MMVQ and forced-MMQ timings for 3 types x 7 widths (>=5 ABA repeats, rocm-smi clock and power echo, test-backend-ops MUL_MAT pass on both routes), the end-to-end np=4/np=8 verify tok/s for each flipped route, and the KLD of each flipped route against the unflipped one, with one verdict per type: flip at width N, keep, or no difference above 2x spread. Stop rule: model Qwen3.8-27B Q8_0 and UD-Q4_K_M, Qwen4-35B-A3B Q8_0 · build Super-Champion 97163a1a5 and upstream >= fda623ac · metric per-kernel time (lower) and verify tok/s (higher) · question: at which width does MMQ beat MMVQ per type on gfx90a · effect vs error: upstream reports +25 to +39% on gfx906 at widths 6..8; act only on >= +3% and > 2x run spread · checkpoints: after Q8_0, after IQ4_XS, after Q4_K · stop on answer: a type whose two routes differ by < 2x spread at every width is closed as no-change · futility: stop the end-to-end leg if no type flips in the kernel sweep
      · gate: none        · inputs: `research/deep-dives/intake-20261206-dec6/d01-pr33448-mmvq-mmq-crossover.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:ggml/src/ggml-cuda/mmvq.cu::ggml_cuda_should_use_mmvq` · `--approach` "Add an env-only forced-route switch (not shipped), sweep both kernels at the real 27B and Qwen4 verify shapes, and record whether MMVQ on CDNA2 drops to one warp per row at widths 5..8. The fork already routes ne11>=5 to MMQ for some types (EXL3-LB1b in C23), so the question is the per-type cut, not whether to route. A flip changes the activation quantizer, so each flipped route re-runs KLD. A measured gfx90a table is the evidence an upstream CDNA2 line would need (INF-88)." · `--acceptance` defaults to the done-when.

### P2: HIP graph reuse across slot-count changes: tail probe, then keyed-cache design

`handoffs/active/kernel-champion-and-promotion.md` · `## Track: autokernel-champion-aggregate` · posture `cheap-screen-now`

- **Project decision:** Close the Wave 31 HIP-graph reuse break when the active slot count changes at np=4/8.
- **Implementation read:** progress/2026-12/2026-12-05-s1.md:L46,L71-L79; handoffs/active/speculative-decoding.md:L251-L257 @ 5d731fe
- **Gap:** Reuse breaks at llama-context.cpp:1850 and llama-graph.h:865-935 on a slot-count change, forcing a full rebuild; two pool attempts regressed np=4. Nobody has measured how much wall time the post-change tail costs, so the fix is unsized.
- **Smallest useful step:** Count and time first (tail probe); write a keyed-cache design only if the tail is at least 5% of wall time.
- **Expected direction:** Lower step time after a slot finishes; no change to outputs (graph replay only).
- **Conditions:** Implementation: host counters only for the probe; the design box is a document. Probe: two bursts per model on a quiet MI210. Activation: any cache change is a later box through champion gates.
- **Rigor:** Frozen input: one recorded np=4 and one np=8 request set per model. Baseline: Super-Champion 97163a1a5. Per-item output: per-step slot count, reuse flag and time. Holdout: the np=8 burst is not used to choose the promotion rule tested on np=4. Denominator: all steps of each burst. Decision rule: under 5% of wall time closes; otherwise promote or key.
- **Ledger rows:** D6-3581-00, D6-3602-01, D6-3613-01

```text
- [ ] **HIP-GRAPH-REUSE-TAIL-PROBE-1** [inference] Count HIP graph reuse and rebuilds per decode step in MI210 np=4 and np=8 bursts as the active slot count falls, report the share of wall time spent in steps after the first slot-count change and in steps with exactly one active slot, and test promoting the last active slot to the already-captured np=1 graph.
      · done when: a JSON receipt lists per-step active slot count, graph reused yes/no and step time for one np=4 and one np=8 burst on Qwen3.8-27B with DFlash2 and on Qwen4-35B-A3B without speculation, gives the wall-time share of post-change steps and of one-slot steps, and records the paired step time of the one-slot tail with and without np=1 graph promotion, with a verdict: promote, key the cache, or close below 5% of wall time. Stop rule: model Qwen3.8-27B Q8_0 + DFlash2 and Qwen4-35B-A3B Q8_0 · build Super-Champion 97163a1a5 · metric step time ms (lower) and rebuild count (lower) · question: how much wall time follows a slot-count change · effect vs error: Wave 31 saw 31.99 to 63.63 ms per step after the break; a share under 5% of burst wall time is not worth a branch · checkpoints: np=4 burst, then np=8 · stop on answer: share < 5% on both closes the box · futility: none beyond two bursts per model
      · gate: none        · inputs: `research/deep-dives/intake-20261206-dec6/d06-perence-engine.md` `research/deep-dives/intake-20261206-dec6/d13-kv2-js2.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:src/llama-context.cpp` · `--approach` "Wave 31 found reuse breaks at llama-context.cpp:1850 and llama-graph.h:865-935 when the active slot count changes (progress/2026-12/2026-12-05-s1.md:L46). Two earlier pool attempts regressed np=4. This probe only counts and times: host counters per step, no new pool. The tail share decides between a narrow N-to-1 promotion and the keyed cache in the gated design box." · `--acceptance` defaults to the done-when.

```text
- [ ] **HIP-GRAPH-SLOTMODE-KEY-DESIGN-1** [non-inference] Write the design for a HIP graph cache keyed by slot-count bucket and speculation mode so a slot-count or mode change hits a pre-captured graph instead of a rebuild, with the bucket list, the per-graph memory measured on MI210 and the invalidation rules.
      · done when: a design note in the handoff names the reuse predicate that fails today, the key (slot-count bucket x spec mode x verify width), at most 8 buckets x 2 modes, the measured or bounded HBM cost per captured graph, and a go or no-go line that cites the tail-probe receipt.
      · gate: HIP-GRAPH-REUSE-TAIL-PROBE-1        · inputs: `research/deep-dives/intake-20261206-dec6/d13-kv2-js2.md` `research/deep-dives/intake-20261206-dec6/w2d-kv2-code-gatesight-js2-code.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:src/llama-graph.h` · `--approach` "JS2 pre-captures one graph per mode; vLLM keys on padded size x query length and SGLang uses power-of-two buckets up to 128 (read from the JS2 repo at 9b91689). The design copies the keying idea only. It is a document, gated on the tail probe so it is not written if the tail is under 5% of wall time." · `--acceptance` defaults to the done-when.

### P3: Speculation on/off curve against np

`handoffs/active/speculative-decoding.md` · `## Track: dflash2-block-drafter-experimental-build` · posture `cheap-screen-now`

- **Project decision:** Decide when speculation should be on at np>1 for the served MI210 models.
- **Implementation read:** handoffs/active/speculative-decoding.md:L100-L101,L263-L265,L383-L386; progress/2026-12/2026-12-05-s1.md:L71-L79 @ 5d731fe
- **Gap:** Lane data has np=4 budget arms slightly under baseline and a controller replay marked no-go, but no spec-on/off pair at each np. JS2's released code uses a manual threshold, so it offers no profiler to borrow.
- **Smallest useful step:** One ABBA on/off curve over np per model, ending in a one-line rule.
- **Expected direction:** Higher aggregate throughput at np above the crossover by turning speculation off; lossless either way.
- **Conditions:** Implementation: none (existing flags). Probe: MI210 serving window. Activation: a recipe change goes through the stack-change package.
- **Rigor:** Frozen input: one greedy request set with digest. Baseline: speculation on at every np (current recipe). Per-item output: per-request timings and acceptance. Holdout: np 2 and 6 are run only to confirm a sign change found at 1, 4, 8. Denominator: all requests, failures counted. Decision rule: ratio outside 1.00 +/- 2x ABBA spread.
- **Ledger rows:** D6-3602-00, D6-3613-00

```text
- [ ] **SPEC-NP-ONOFF-CURVE-1** [inference] Measure speculation on versus off throughput on MI210 at np = 1, 2, 4, 6 and 8 for Qwen3.8-27B with the production DFlash2 drafter and for Qwen4-35B-A3B with MTP, and record the np above which speculation loses as a one-line serving rule.
      · done when: a JSON receipt holds paired ABBA spec-on and spec-off aggregate tok/s, p50 and p95 inter-token latency and acceptance at each np for both models on one frozen greedy request set, and states the crossover np per model or that speculation wins at every measured np. Stop rule: model Qwen3.8-27B Q8_0 + DFlash2, Qwen4-35B-A3B Q8_0 + MTP · build Super-Champion 97163a1a5 · metric aggregate tok/s ratio on/off (higher) · question: at which np does speculation stop paying · effect vs error: np=4 arms sit 2-3% under baseline, so require a ratio outside 1.00 +/- 2x ABBA spread · checkpoints: np 1, 4, 8 first, then 2 and 6 only if the sign changes between neighbours · stop on answer: same sign at 1, 4 and 8 closes the curve · futility: stop a model whose ratio is within spread at all three
      · gate: none        · inputs: `research/deep-dives/intake-20261206-dec6/d13-kv2-js2.md` `research/deep-dives/intake-20261206-dec6/w2d-kv2-code-gatesight-js2-code.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/benchmark/p5_qwen4_dflash2_specfit_audit.py` · `--approach` "JS2 switches speculation off above a load threshold; its released code uses a manual threshold (default 64) rather than a profiler. Lane data has np=4 confidence-budget arms at 0.968-0.982x of the best baseline and Wave 31 non-spec step times, but no spec-on/off pair per np. One curve per model replaces a controller if the crossover is clean. Record the 32K-context aggregate rate per np as well; the harness-adapter projection (HARNESS-ADAPTER-QWEN4-OWN-RL-EXPLORE-1) reads it." · `--acceptance` defaults to the done-when.

### P4: KV cost share receipt and offline Octave quality check

`handoffs/active/kv-cache-program.md` · `## Track: kv-unified-stack-rollout` · posture `cheap-screen-now`

- **Project decision:** Decide whether any smaller KV format or shared-KV drafter is worth port work on the MI210 long-context lanes.
- **Implementation read:** handoffs/active/CURRENT-CAMPAIGN.md:L31; handoffs/active/long-context-program.md:L94 @ 5d731fe; vLLM PR 59774 at 678cc6e (read in dives d02, w2a)
- **Gap:** The served cache is q8_0 K with q4_0 V. The share of step time and bytes that KV reads take at d64k-d128k is not recorded per model, and Qwen4 keeps KV in 10 of 40 layers. Octave's quality is shown on random data and in a design doc, not by a shipped real-K/V script.
- **Smallest useful step:** A share receipt from existing traces, then an offline CPU quality check with the PR's reference quantizer.
- **Expected direction:** Either a capacity gain at equal quality or a closed question; no kernel is written before both numbers exist.
- **Conditions:** Implementation: none for the receipt; a K/V dump hook and numpy for the quality check. Probe: existing traces first, short rocprof runs only for missing cells; quality check runs on the Zen 5 host. Activation: a port is a monitor with a stated trigger.
- **Rigor:** Frozen input: trace files and the K/V dumps with digests. Baseline: served q8_0 K / q4_0 V cache. Per-item output: per-layer errors and per-document KLD. Holdout: at least 3 long documents not used for any tuning. Denominator: all layers dumped and all formats reported. Decision rule: pass only at or below served KLD with fewer bytes.
- **Ledger rows:** D6-3575-00, D6-3575-01, D6-3603-00, D6-3605-00, D6-3605-01

```text
- [ ] **KV-ATTN-SHARE-RECEIPT-1** [inference] Produce one receipt of KV bytes and attention time as a share of decode and verify on MI210 at d64k and d128k (np 1 and np 4) for Qwen3.8-27B and Qwen4-35B-A3B under the served q8_0 K and q4_0 V cache, including draft-cache bytes and draft-step share for DFlash2 at np 4 and 8.
      · done when: a JSON receipt gives, per model and depth, KV bytes per token from config arithmetic, KV bytes read per step as a share of HBM bytes read, flash-attention kernel time as a share of step time from rocprof traces, and draft-KV bytes and draft-step share from the server load log and round trace, with the upper bound on decode gain from a 2x smaller KV stated per cell. Stop rule: model Qwen3.8-27B Q8_0, Qwen4-35B-A3B Q8_0 · build Super-Champion 97163a1a5 · metric share of step time and of bytes (descriptive) · question: is KV read cost large enough that a smaller KV format changes decode speed · effect vs error: long-context-program.md records KV reads near 10% of HBM bytes on 27B; kernel-time shares are stable to about 2% across 3 reps · checkpoints: existing traces, then missing cells · stop on answer: attention share < 15% of step time at d128k on both models makes smaller KV a capacity-only question · futility: none
      · gate: none        · inputs: `research/deep-dives/intake-20261206-dec6/d02-octave-kv.md` `research/deep-dives/intake-20261206-dec6/w2a-vllm-octave-kv-pr.md` `research/deep-dives/intake-20261206-dec6/d14-dstreamer-spancast-drafters.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:data/c26-campaign-20261130` · `--approach` "Reuse existing 27B d128k rocprof kernel tables first; add one 30-minute rocprof run per model only where a trace is missing. Qwen4 holds KV in 10 of 40 layers, so the share may be small. This number decides whether any sub-4-bit KV format (Octave) or shared-KV drafter (DStreamer) addresses a real cost before any port work." · `--acceptance` defaults to the done-when.

```text
- [ ] **KV-OCTAVE-OFFLINE-QUALITY-1** [inference] Run the Octave reference quantizer (vLLM PR 59774 at 678cc6e, CPU PyTorch) offline on real K and V dumps from Qwen3.8-27B full-attention layers and compare attention-output error and teacher-forced KLD of the 3-bit and 3/4-bit formats against the served q8_0 K and q4_0 V cache.
      · done when: a JSON receipt holds per-layer attention-output relative error and next-token KLD for octave k3v3-compact, k3v3 and k3v4 against q8_0 K with q4_0 V on K/V dumped at 32k and 64k from at least 3 held-out long documents, bytes per token per KV head for each format, and a verdict: meets the served-cache KLD at fewer bytes, or does not. Stop rule: model Qwen3.8-27B Q8_0 · build Super-Champion 97163a1a5 · metric KLD vs f16 KV (lower) at equal or fewer bytes · question: does a 3-bit rotated codebook KV meet the served cache quality on our model · effect vs error: served cache mean KLD 0.001482 at d128k; synthetic-data error is 0.19 (3-bit) vs 0.10 (4-bit), so expect 3-bit V to be the weak arm · checkpoints: one layer, then 4 layers, then KLD · stop on answer: any format at or below served KLD with fewer bytes passes · futility: stop if per-layer error of every Octave format exceeds 2x the served cache error on the first 4 layers
      · gate: KV-ATTN-SHARE-RECEIPT-1        · inputs: `research/deep-dives/intake-20261206-dec6/d02-octave-kv.md` `research/deep-dives/intake-20261206-dec6/w2a-vllm-octave-kv-pr.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:src/llama-kv-cache.cpp` · `--approach` "The PR ships tests on random Gaussian data only; no real-K/V quality script exists. Dump K, V and Q through the eval callback, rotate, quantize and dequantize in numpy on the Zen 5 host, and inject the dequantized tensors for the KLD arm. No GPU kernel is written. The fp16-denormal V widening used by the MI300 decode kernel cannot run on gfx90a (fp16 MFMA flushes denormals); the port note in the monitor keeps the 1024+b form." · `--acceptance` defaults to the done-when.

### P5: SAGE-EXL3 mixed-K fixture from public pack headers

`handoffs/active/quantization-and-low-bit.md` · `## Track: iqk-iquant-enablement` · posture `primitive-now`

- **Project decision:** Give the EXL3 mixed-K dispatch path a real Qwen4 allocation to test against, and learn which tensor families a strong allocation protects.
- **Implementation read:** handoffs/active/quantization-and-low-bit.md:L80,L272 @ 5d731fe
- **Gap:** EXL3-5 mixed-K metadata was built against local fixtures; no real Qwen4 mixed-K pack has been read. The SAGE method is unpublished but the packs carry K per tensor.
- **Smallest useful step:** Header-only read of two public packs into a fixture and a histogram.
- **Expected direction:** Better test coverage for mixed-K dispatch and a prior for GGUF per-tensor type maps; no model quality claim.
- **Conditions:** Implementation: a reader script and one test. Probe: download only (about 41 GB of trunk shards). Activation: none.
- **Rigor:** Deterministic infrastructure: no holdout applies. Frozen input: pack revisions and file digests. Conformance: fixture loads through the mixed-K metadata path; byte sums per family are compared with the on-disk sizes. Denominator: every tensor listed.
- **Ledger rows:** D6-3576-00, D6-3577-00

```text
- [ ] **EXL3-SAGE-KHIST-FIXTURE-1** [non-inference] Read the safetensors headers of the two public SAGE-EXL3 Qwen4-35B-A3B packs (4.65 and 3.27 bpw), record the per-tensor K and codebook by tensor family, and keep the result as a mixed-K fixture for the EXL3 dispatch metadata and as a prior for a GGUF per-tensor type map.
      · done when: a JSON fixture lists shape, K, codebook and bytes for every trellis tensor of both packs, sums bytes per family (shared expert, routed experts, GDN, QSA, MTP), diffs the two allocations per family, and a test loads the fixture through the EXL3-5 mixed-K metadata path with zero unsupported K values or names the unsupported ones.
      · gate: none        · inputs: `research/deep-dives/intake-20261206-dec6/d03-sage-exl3-quants.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:tests` · `--approach` "Header-only read of the trunk shards (about 41 GB for both packs; the 41 GB n-gram sidecar is skipped). The SAGE allocation method is unpublished, but the files are self-describing, so the K histogram shows which families it protects when the budget shrinks. The card KLD figures are not adopted as a gate because the dataset and token count are not stated. Also list K per expert tensor: if the packs give routed experts different bit widths, that is a prior for MOE-TOPR-CORRECTION-KLD-PROBE-1." · `--acceptance` defaults to the done-when.

### P6: GGUF recipe search: layer-error proxy and one-tensor Hessian scale refit

`handoffs/active/quantization-and-low-bit.md` · `## Track: iqk-iquant-enablement` · posture `cheap-screen-now`

- **Project decision:** Spend the GGUF recipe-search candidate budget well, and decide whether a requantization pass belongs after it.
- **Implementation read:** handoffs/active/quantization-and-low-bit.md:L264,L287,L297-L300 @ 5d731fe; llama.cpp ggml-quants.c at 4f96610ea3b7 (read in dive w3c)
- **Gap:** The search scores every candidate with full held-out KLD (10-25 minutes each) and has no cheap pre-filter. The quantizer uses a diagonal imatrix only; no test shows whether a block-Hessian refit helps at 4 bits.
- **Smallest useful step:** A layer-error proxy checked against KLD on the first 20 candidates, and a one-tensor same-bytes refit probe.
- **Expected direction:** Fewer full KLD runs per useful candidate; possibly lower error at identical bytes and kernels.
- **Conditions:** Implementation: eval-callback dump and an offline refit script. Probe: CPU host, plus scorer runs the search already does. Activation: a pre-filter or a requantization pass is adopted only on the stated thresholds.
- **Rigor:** Frozen input: REFTRACES search split with digest; calibration and held-out token splits for the refit. Baseline: full-KLD scoring; stock imatrix Q4_K. Per-item output: per-candidate and per-arm values. Holdout: the final split of REFTRACES is never used; refit is judged on a disjoint activation split. Denominator: all 20 candidates and all arms. Decision rule: rho >= 0.8 with lower bound >= 0.5; refit >= 3% held-out.
- **Ledger rows:** D6-3589-00, D6-3590-00, D6-3607-00, D6-3621-00

```text
- [ ] **GGUF-RECIPE-LAYER-PROXY-1** [inference] Compute a per-layer output-error signal (candidate against the frozen reference on the search-split tokens) for the first 20 scored GGUF-RECIPE-SEARCH candidates and report its rank correlation with the scorer KLD, so later candidates can be pruned before full KLD.
      · done when: a JSON receipt holds per-layer output MSE and the scorer KLD for 20 candidates, the Spearman rho between summed layer error and KLD with a bootstrap interval, and a verdict: use as a pre-filter (rho >= 0.8 and the best 5 by KLD all inside the best 10 by proxy) or do not. Stop rule: model the GGUF-RECIPE-SEARCH target · build as that box · metric Spearman rho of proxy vs KLD (higher) · question: can a cheap layer-error proxy rank candidates well enough to skip full KLD · effect vs error: with n=20 a true rho of 0.8 has a 95% interval of roughly 0.55-0.92 · checkpoints: 10 candidates, then 20 · stop on answer: rho >= 0.8 with lower bound >= 0.5 adopts the pre-filter · futility: rho < 0.4 at 10 candidates stops
      · gate: GGUF-RECIPE-REFTRACES        · inputs: `research/deep-dives/intake-20261206-dec6/d09-quantforge-chalice.md` `research/deep-dives/intake-20261206-dec6/w2b-soar-soscale-tap.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:tools/imatrix` · `--approach` "QuantForge steers its search with a paired full-precision twin and per-stage re-measurement instead of one scalar; its own ablation shows scalar-only control loses most of the gain (n=4). Its W4A4 specifics do not transfer to weight-only GGUF. Reuse the eval-callback pass; no new search machinery. The 20 candidates are the first ones the search scores, so this runs beside the search, not after it." · `--acceptance` defaults to the done-when.

```text
- [ ] **Q4K-HESSIAN-SCALE-REFIT-PROBE-1** [inference] On one Q4_K tensor of a served model, compare at identical bytes the stock imatrix quantizer, an imatrix-weighted exact-error refit of the sub-block scales, mins and super-block d and dmin, and a damped block-Hessian refit, by layer-output error on a held-out calibration split and by scorer KLD with that one tensor replaced.
      · done when: a JSON receipt holds held-out layer-output error for stock Q4_K, the imatrix-weighted exact refit and the block-Hessian refit on one 4096-wide tensor, proof that each output is a legal Q4_K block stream (round trip through ggml dequantize), the single-tensor-swap KLD for each arm, and a verdict: a requantization pass after recipe search is worth building (block-Hessian arm gains >= 3% on held-out data), or the idea is closed for Q4_K. Stop rule: model one served Q4_K model (27B class) · build Super-Champion 97163a1a5 quantizer · metric held-out layer-output error reduction % and single-tensor KLD (lower) · question: does a block-Hessian refit beat imatrix Q4_K at the same bytes · effect vs error: exact error is deterministic; require >= 3% held-out reduction and KLD not worse · checkpoints: imatrix-weighted refit, then block-Hessian refit · stop on answer: block-Hessian arm >= 3% on held-out decides to scope a pass · futility: both arms < 3% or a gain that vanishes on held-out data closes the idea for Q4_K
      · gate: GGUF-RECIPE-REFTRACES        · inputs: `research/deep-dives/intake-20261206-dec6/d09-quantforge-chalice.md` `research/deep-dives/intake-20261206-dec6/w2b-soar-soscale-tap.md` `research/deep-dives/intake-20261206-dec6/w3c-hscale-scalesearch-nv-local-hessian.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:ggml/src/ggml-quants.c` · `--approach` "CHALICE and SoScale report gains from Hessian-aware scale and code search on FP4 formats; H-Scale reaches about 80% of a scale-only oracle with a diagonal weighting that is the same statistic as the imatrix; NVIDIA ships a block-Hessian encoder for the 1-2 bit GGML types and says it helps most there. Stock Q4_K already runs a weighted scale search per sub-block, and the lane's NARIQ-IMX-1 moved Q4_K KLD by less than 2 standard errors, so headroom at 4 bits is doubtful. One tensor, CPU only, same bytes and kernels, judged on held-out activations." · `--acceptance` defaults to the done-when.

### P7: CPU Q8_0 batch- and thread-invariance byte test

`handoffs/active/cpu-decode-roofline-program.md` · `## Track: cpu-decode-roofline-program` · posture `primitive-now`

- **Project decision:** Know whether CPU Q8_0 results are byte-identical across batch width and thread count, which CPU speculative verify and receipts assume.
- **Implementation read:** handoffs/active/cpu-decode-roofline-program.md:L163 @ 5d731fe; llm.asm at f9e1d34 (read in dive d05)
- **Gap:** The fork uses the same bias trick as llm.asm but no test records whether its float accumulation order is invariant to ne11 and thread count.
- **Smallest useful step:** One test with a scalar fixed-order reference and a batch x thread byte-compare sweep.
- **Expected direction:** A stated invariance property (or a named divergence) for the CPU lane; no speed change.
- **Conditions:** Implementation: a test file only. Probe: runs on the Zen 5 host without a model. Activation: none.
- **Rigor:** Deterministic infrastructure: no holdout applies. Frozen input: fixed synthetic weights and inputs with seed. Conformance: scalar reference, all configuration pairs compared, first differing byte reported. Denominator: all 8 x 4 x 2 configurations.
- **Ledger rows:** D6-3580-00

```text
- [ ] **CPU-Q8-BATCH-THREAD-BYTE-EXACT-1** [non-inference] Add a test that byte-compares the fork's Q8_0 mul_mat output per row and token across batch widths ne11 in {1,2,5,8,16,31,32,64} and thread counts {1,24,48,96} on the Zen 5 host, with the AVX-512 path on and off, against a scalar fixed-order reference.
      · done when: the test runs on one Q8_0 weight shape with fixed synthetic inputs and reports, per configuration pair, zero differing bytes or the first differing row and token; the result names whether Q8_0 prefill and verify are batch- and thread-invariant byte for byte on the EPYC 9655.
      · gate: none        · inputs: `research/deep-dives/intake-20261206-dec6/d05-llmasm-pr137-vnni-prefill.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:tests` · `--approach` "llm.asm PR 137 gets byte identity by construction: exact int32 block sums and one float step per block in a fixed order. The fork uses the same bias trick but its accumulation order across batch width and threads is not recorded. This is a test only, about 60 lines, no kernel change. If bytes differ, CPU greedy equivalence for speculative verify cannot rely on batch invariance and a fixed-order reduction becomes a candidate. Put it in the same test file as the Q8_0 vec_dot variant test of CPU-LOGIT-HASH-DETERMINISM-PROBE-1. The batch-width axis is the new part; the Dec 5 code reading places the thread-count dependence in flash-attention split-KV, so the thread axis here is a control." · `--acceptance` defaults to the done-when.

### P8: MTP draft head: lm_head share, then context rows for the 32k sub-head

`handoffs/active/speculative-decoding.md` · `## Track: speculative-decoding-mtp-refresh` · posture `cheap-screen-now`

- **Project decision:** Decide whether a trimmed MTP draft head can become a default rather than an under-4k opt-in.
- **Implementation read:** handoffs/active/speculative-decoding.md:L30 @ 5d731fe; upstream commit 04b24aa5 (read in dive d10)
- **Gap:** The 32k sub-head gains at d1k and loses at d32k through lost acceptance; the lm_head share of a draft step is known for one profile only; upstream's d2t trim has no converter and no Qwen4 support.
- **Smallest useful step:** Measure the lm_head share first; if it can pay, add context rows and re-run the failing d32k cell.
- **Expected direction:** Faster draft steps at long context with acceptance preserved; target output unchanged (verify keeps the full head).
- **Conditions:** Implementation: a small change to the sub-head row set. Probe: MI210 profile and Zen 5 ABBA. Activation: default change through the recipe package.
- **Rigor:** Frozen input: prompt sets with digests at d1k and d32k. Baseline: exact head. Per-item output: per-block timings and acceptance per position. Holdout: d1k is run after the d32k decision. Denominator: all blocks. Decision rule: the existing +3% keep gate with acceptance within 1 pp.
- **Ledger rows:** D6-3583-00, D6-3593-00

```text
- [ ] **MTP-LMHEAD-SHARE-1** [inference] Measure the lm_head share of one MTP draft step on MI210 and on Zen 5 for Qwen3.6-35B-A3B-MTP and Qwen4-35B-A3B at draft depth 1 and 3, with the full head and with the existing 32k draft-vocabulary sub-head.
      · done when: a JSON receipt gives lm_head time and total draft-step time per device, model, depth and head (3 repeats), and the ceiling on draft-step speedup from any trimmed head, with a verdict: trimmed-head work can pay (share >= 5% on either device) or cannot. Stop rule: model Qwen3.6-35B-A3B-MTP Q8_0, Qwen4-35B-A3B Q8_0 · build Super-Champion 97163a1a5 · metric lm_head share of draft step (descriptive) · question: what is the most a trimmed draft head can save · effect vs error: Wave 31 profile has lm_head 390.7 of 6415.9 us (6.1%) per token; kernel-time spread under 2% at 3 repeats · checkpoints: MI210, then Zen 5 · stop on answer: share < 5% on both devices closes trimmed-head work · futility: none
      · gate: none        · inputs: `research/deep-dives/intake-20261206-dec6/d10-llamacpp-mtp-prs.md` `research/deep-dives/intake-20261206-dec6/d07-tqllm-basalt-engines.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:src/models/qwen4exp.cpp` · `--approach` "Upstream PR 29143 adds a d2t trimmed draft vocabulary for qwen35 and qwen35moe only, with no converter; tqLLM and Basalt use the same idea. The fork has LLAMA_MTP_DRAFT_VOCAB, which gained at d1k and lost at d32k. Before any conversion or training work, the share of lm_head in a draft step bounds what a trimmed head can return. Take the shares in the same instrumented run as SPEC-VERIFY-CPU-SAMPLER-TIMING-1: the served verify sampler runs on the CPU, so report lm_head, logits device-to-host copy and sampler as separate lines of one step breakdown." · `--acceptance` defaults to the done-when.

```text
- [ ] **MTP-DRAFTVOCAB-CTXROWS-AB-1** [inference] Add the prompt's most recent tokens and the anchor token to the rows scored by the 32k draft-vocabulary sub-head and re-run the d1k and d32k ABBA against the exact head and the plain sub-head.
      · done when: a JSON receipt holds 4 ABBA blocks at d1k and d32k for exact head, sub-head and sub-head plus context rows on Q38FN with MTP on Zen 5 48T, with acceptance per draft position, tok/s and zero differences in accepted output against the exact arm, and a verdict against the existing +3% keep gate at both depths. Stop rule: model Q38FN UD-IQ4_XS + MTP · build Super-Champion 97163a1a5 · metric tok/s (higher) and acceptance pp · question: do context rows remove the d32k acceptance loss of the sub-head · effect vs error: prior result +14.91% at d1k and -4.44% at d32k with acceptance -4.18 pp; ABBA spread about 1% · checkpoints: d32k first (the failing cell), then d1k · stop on answer: d32k >= +3% over exact with acceptance within 1 pp passes · futility: d32k acceptance still more than 2 pp under exact after 2 blocks stops
      · gate: MTP-LMHEAD-SHARE-1        · inputs: `research/deep-dives/intake-20261206-dec6/d07-tqllm-basalt-engines.md` `research/deep-dives/intake-20261206-dec6/d10-llamacpp-mtp-prs.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:src/models/qwen4exp.cpp` · `--approach` "The plain 32k sub-head loses acceptance at long context because copied prompt tokens fall outside the fixed row set. Basalt's draft head adds context rows per request; tqLLM's subset head does not. This is the one change that could turn the sub-head from an under-4k opt-in into a default. Gated on the lm_head share so it is skipped if the head is too small a part of the step." · `--acceptance` defaults to the done-when.

### P9: Qwen4 MTP hidden-norm fix: presence check and paired acceptance A/B

`handoffs/active/model-evaluation-queue.md` · `## Track: qwen-mtp-llamacpp-port` · posture `cheap-screen-now`

- **Project decision:** Trust MTP acceptance numbers on Qwen4 and decide whether depth >= 2 is worth running.
- **Implementation read:** handoffs/active/speculative-decoding.md:L30,L263; handoffs/active/model-evaluation-queue.md:L233-L236,L362; progress/2026-12/2026-12-05-s2.md:L3-L12 @ 5d731fe; upstream commit 0a069810 (read in dive d10)
- **Gap:** The fork branched from v11 with a Dec 4 Qwen4 sync and probably lacks the hnorm change; the new loader is strict about tensor shape; Q38FN shares the graph with an unknown training convention.
- **Smallest useful step:** Presence check, shape dump, then a paired 40-prompt acceptance A/B per model with an old-binary fallback.
- **Expected direction:** Higher acceptance at draft positions 2 and 3 if the fix applies; no change to target output.
- **Conditions:** Implementation: a two-hunk cherry-pick on a lane branch cut from `champion/llama-cpp`. Probe: MI210 and Zen 5 windows. Activation: adoption per model family through the fold gates.
- **Rigor:** Frozen input: 40 prompts with digest and the GGUF digests. Baseline: current fork binary. Per-item output: accepted tokens per position per prompt. Holdout: the 20 mixed-chat prompts are not used for the code-arm stop rule. Denominator: all drafted tokens, load failures counted. Decision rule: stated stop-on-answer and futility bounds; Q38FN reject rule.
- **Ledger rows:** D6-3592-00, D6-3592-01, D6-3592-02

```text
- [ ] **QWEN4-MTP-HNORM-AB-1** [inference] Check whether the fork contains upstream commit 0a069810 (MTP hidden norm over the full hc*n_embd width), record the nextn.hnorm tensor shape of every Qwen4 and Q38FN MTP GGUF in the registry, and run a paired old-versus-new acceptance A/B on Qwen4-35B-A3B (MI210 and Zen 5) and separately on Q38FN, keeping the old binary as fallback.
      · done when: a JSON receipt holds the merge-base result, the hnorm shape per registry GGUF with a one-token load on the patched binary, and for 40 frozen greedy prompts (20 code copy/edit, 20 mixed chat, >= 256 tokens each, depth 3) the accepted-token count per draft position for old and new binaries on both devices and on Q38FN, zero token differences in no-speculation output, and a per-model verdict: adopt, gate per model family, or reject. Stop rule: model Qwen4-35B-A3B Q8_0, Q38FN UD-IQ4_XS + MTP · build Super-Champion 97163a1a5 with and without the 2-hunk change · metric accepted tokens per draft position (higher) · question: does the global hidden norm raise MTP acceptance at depth >= 2 on our GGUFs · effect vs error: about 10k drafted tokens per arm gives acceptance SE near 0.5 pp; the upstream commit message claims a gain only for self-fed draft steps · checkpoints: 20 prompts, then 40 · stop on answer: code-arm position 2+3 acceptance up >= 3 pp with interval excluding 0 at 20 prompts · futility: |delta| < 1 pp with interval width < 2 pp at 40 prompts; reject on Q38FN if any position falls > 1 pp
      · gate: QWEN4-MTP-EHPROJ-PR33702-PORT-1        · inputs: `research/deep-dives/intake-20261206-dec6/d10-llamacpp-mtp-prs.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:src/models/qwen4exp.cpp::graph_mtp` · `--approach` "The upstream change is two hunks: hnorm loads as one flat hc*n_embd weight and the norm runs before the reshape, on every draft step including depth 1. The stored bytes are unchanged, but the new loader is strict about shape, so local conversions are checked first. Q38FN shares the graph but its MTP training convention is not known here, so it gets its own arm and a reject rule. All lane MTP acceptance numbers on Qwen4 predate this check. Both patches edit graph_mtp in qwen4exp.cpp; cherry-pick 0a069810 on top of the PR 33702 port, on a lane branch cut from champion/llama-cpp." · `--acceptance` defaults to the done-when.

### P10: AutoKernel keep-gate hardening against reward hacking and weak oracles

`handoffs/active/autokernel-akx-program.md` · `## Track: autokernel-cross-workload-keep-gate` · posture `primitive-now`

- **Project decision:** Make the AutoKernel keep gate resistant to reward hacking and weak oracles before any search resumes.
- **Implementation read:** handoffs/active/autokernel-akx-program.md:L31,L49-L52,L148,L213-L229; handoffs/active/autokernel-loop.md:L223-L224; handoffs/active/holds.yaml (op-ak-hold, launch_only) @ 5d731fe
- **Gap:** The gate has bit identity, guard bands, source hardening, canaries and boundary/race seeds. It lacks a pre-declared hash-pinned acceptance file, a byte pin linking correctness to timing, a call-target allowlist, hidden cases, address rotation, mutation evidence beyond two families, a per-element numeric bound, and a written denormal rule.
- **Smallest useful step:** Eight boxes on the retained standalone gate library: five offline tooling boxes and three targeted device runs.
- **Expected direction:** Fewer false keeps; champions must keep passing with zero false rejects.
- **Conditions:** Implementation: offline tooling and replays over retained receipts. Probe: three boxes need a quiet MI210 or Zen 5 for paired runs, permitted as targeted A/Bs. Activation: no search loop is launched; op-ak-hold stays in force.
- **Rigor:** Deterministic infrastructure for five boxes: frozen input is the retained receipt set (211 champion cases, 117 keeps) with digests; conformance by seeded cheat and fault fixtures, refusal branches and zero false rejects on champions. The three device boxes: baseline is the champion against itself or known-good kernels; per-item output per op or mutant; holdout is the hidden case set and held-back mutants; denominator is all ops and all mutants with survivors listed; decision rules are stated per box.
- **Ledger rows:** D6-3575-03, D6-3585-00, D6-3585-01, D6-3591-00, D6-3591-01, D6-3591-02, D6-3591-04, D6-3608-00, D6-3609-00, D6-3615-00, D6-3615-01, D6-3624-00, D6-3625-00, D6-3626-00, D6-3626-01

```text
- [ ] **AKX-TASK-ACCEPTANCE-FILE-1** [non-inference] Add a per-kernel-task acceptance file that is written and hash-pinned before a candidate exists and that the keep gate checks: equivalence tier (exact bytes on a named case-set hash, or numeric with stated thresholds), permitted change class, output write extents, allowed dispatched kernels and library calls, case-table digests and the significance rule; the gate refuses a keep when the file hash differs from the hash recorded at task start, and replays the candidate on a pristine anchor tree.
      · done when: acceptance files exist for the 8 ops of the canary box, a replay of the recorded MI210 champion receipt (211 cases) through the gate with those files gives zero false rejects, and seeded candidates that edit the acceptance file, edit a reference file, or change reduction order under an exact-tier file are each refused, all in a unit test.
      · gate: none        · inputs: `research/deep-dives/intake-20261206-dec6/d08-tacit-cannbench2-acceptance.md` `research/deep-dives/intake-20261206-dec6/w2c-cannbench1-avo.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/kernel_rnd/autokernel` · `--approach` "Tacit and AVO both fix the correctness statement before the agent runs and check it on a fresh copy; CANN Bench content-addresses its case tables. The lane states allowed changes and tiers as prose per box. One file per task turns that prose into a checked input. Offline tooling and replay only; no search loop is started (op-ak-hold)." · `--acceptance` defaults to the done-when.

```text
- [ ] **AKX-ARTIFACT-BYTE-PIN-1** [non-inference] Record the sha256 of the timed artifact (HIP code object or shared library, CPU shared object) in both the correctness leg and the timing leg of a keep and refuse a keep when the digests differ or one is missing; report how many recorded keeps already satisfy this.
      · done when: a unit test refuses a keep whose two digests differ or are absent, and a replay over the 117 recorded keeps reports the count with both digests present and equal.
      · gate: none        · inputs: `research/deep-dives/intake-20261206-dec6/d08-tacit-cannbench2-acceptance.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/kernel_rnd/autokernel` · `--approach` "Tacit patches a binary only when the build matches the proved bytes; CANN reuses one build across correctness and timing. Lane receipts carry execution and request digests, but a keep is not refused when the binary that passed correctness is not the one that was timed. Offline replay only." · `--acceptance` defaults to the done-when.

```text
- [ ] **AKX-DISPATCH-ALLOWLIST-SCAN-1** [non-inference] Record the dispatched kernel symbols and library call targets of a candidate in the correctness and timed legs and fail a keep when it adds a vendor library route, a host copy or synchronization in the timed region, or reuse of the incumbent kernel, unless the task acceptance file allows it.
      · done when: three seeded cheat fixtures (candidate calls a vendor BLAS route, candidate computes on the host with a copy back, candidate memoizes on the source pointer) are all flagged and current champions raise zero flags, in a test that runs without launching the search loop.
      · gate: AKX-TASK-ACCEPTANCE-FILE-1        · inputs: `research/deep-dives/intake-20261206-dec6/d08-tacit-cannbench2-acceptance.md` `research/deep-dives/intake-20261206-dec6/w2c-cannbench1-avo.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/kernel_rnd/autokernel` · `--approach` "CANN Bench restricts built-in kernel calls because agents rerouted work to library kernels. The lane has static source hardening and a fallback refusal, not a call-target allowlist. GPU side: rocprof or roctracer kernel names; CPU side: undefined-symbol and call-target diff. The allowlist lives in the acceptance file, hence the gate." · `--acceptance` defaults to the done-when.

```text
- [ ] **AKX-HIDDEN-CASES-1** [non-inference] Add hidden gate cases produced by a seeded shape, dtype and alignment generator whose seed and outputs are stored outside every path a planner can read, at four times the visible case count with the same coverage rules and a degeneracy check, and require them to pass for a keep.
      · done when: hidden sets exist for the 8 ops of the canary box, champions pass them with zero false rejects, the seeded boundary and race faults are caught on the hidden set at a rate at least equal to the visible set, the generator rejects degenerate sets (repeated shapes, constant outputs, empty read set), and a test shows the planner sandbox cannot read the seed.
      · gate: AKX-TASK-ACCEPTANCE-FILE-1        · inputs: `research/deep-dives/intake-20261206-dec6/d08-tacit-cannbench2-acceptance.md` `research/deep-dives/intake-20261206-dec6/w2c-cannbench1-avo.md` `research/deep-dives/intake-20261206-dec6/w3a-kernel-oracle-mutation-forgekernel.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/kernel_rnd/autokernel` · `--approach` "CANN Bench holds 80 of 100 cases per operator hidden; its season-2 paper reports the leader's public score above its hidden score. The mutation-analysis paper adds that hidden inputs only help when they vary shape and alignment, not just scale. Visible named case sets in the lane can be overfitted once any search resumes. Seed the generator with the TensorLean trigger shapes listed in AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 (2^31 offsets, zero length, leading -inf rows)." · `--acceptance` defaults to the done-when.

```text
- [ ] **AKX-ADDR-ROTATION-TIMING-1** [inference] Add input-address and base-alignment rotation to op-level timing (a pool of input copies larger than the cache, cycled per iteration, and base offsets of 0, 4, 16 and 64 bytes) and measure whether fixed-buffer timing flatters any of the 8 canary-box ops on MI210 and Zen 5.
      · done when: a JSON receipt holds, for each of the 8 ops on each device, the paired median of the champion timed against itself with fixed and with rotated buffers and the A/A noise, flags every op whose median moves by more than the A/A noise, and shows the canary cases pass at all four base offsets. Stop rule: model none (op-level) · build Super-Champion 97163a1a5 · metric median op time fixed vs rotated (descriptive) · question: does fixed-address timing bias the op-level screen · effect vs error: unknown; compare against the measured A/A noise of each op · checkpoints: MI210 ops, then Zen 5 ops · stop on answer: no op beyond A/A noise on a device closes that device with rotation left optional · futility: none
      · gate: none        · inputs: `research/deep-dives/intake-20261206-dec6/d08-tacit-cannbench2-acceptance.md` `research/deep-dives/intake-20261206-dec6/w2c-cannbench1-avo.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/kernel_rnd/autokernel` · `--approach` "CANN Bench rotates input addresses during timing so a kernel cannot win by caching on a pointer or on warm lines. The lane's op-level perf mode pairs anchor and candidate on fixed buffers. Pool sizes: above 8 MB for MI210 L2 and above 32 MB for a Zen 5 CCD L3. A targeted paired run on a quiet device, not a loop launch." · `--acceptance` defaults to the done-when.

```text
- [ ] **AKX-MUTATION-KILL-TABLE-1** [inference] Plant about 20 rule-style mutants (precision, boundary, synchronization, index and tie-break) in one known-good HIP kernel and one AVX-512 kernel, run each through the full keep gate, give each survivor a bounded structured-value witness search (zeros, near-zero, extreme magnitude, sign patterns, sparsity, tail boundary and cancellation rows, about 100 cases) and report the kill rate per family with remaining survivors listed as unresolved, and add a vacuity check that fails any numeric-tier case an all-zeros or constant output would pass.
      · done when: a JSON receipt lists each mutant, its family and killed yes/no with the killing case on both devices, every survivor of the gate has a recorded witness-search result and is either killed by a new canary added in the same change or listed as unresolved (never as equivalent), and a test shows an all-zeros and a constant output fail the numeric-tier check on the longest-KV softmax or attention case. Stop rule: model none (op-level) · build Super-Champion 97163a1a5 · metric mutants killed / planted per family · question: which fault families can pass the keep gate today · effect vs error: deterministic · checkpoints: 10 HIP mutants, then 10 AVX-512 · stop on answer: 10 of 10 killed on a device closes that device with no new canary · futility: none
      · gate: none        · inputs: `research/deep-dives/intake-20261206-dec6/w3a-kernel-oracle-mutation-forgekernel.md` `research/deep-dives/intake-20261206-dec6/d08-tacit-cannbench2-acceptance.md` `research/deep-dives/intake-20261206-dec6/w4a-kernelmutate-sound-oracles-addressed-memory.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/kernel_rnd/autokernel` · `--approach` "A mutation study of a public kernel benchmark found its checker missed about one in six witnessed faults, mostly precision faults, because loose tolerances pass near-zero outputs on large reductions. The lane proved boundary and race seeds only. Bit-identity gates are immune; the numeric tiers (NMSE, KLD) are where a vacuous pass can hide. Uses the existing gate runner on the existing case set. A second mutation study found that more random draws barely help (179 faults caught with 32 draws against 177 with 5) while structured value schedules catch far more (289 and 309), so survivors get structured witnesses, not more random cases. Run the table once before and once after AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 lands, so it shows what the new canaries add." · `--acceptance` defaults to the done-when.

```text
- [ ] **AKX-FTZ-DENORMAL-RULE-1** [non-inference] Add to the keep-gate review checklist the rule that fp16 and bf16 MFMA and dot instructions on gfx90a flush denormal inputs and outputs to zero, so a kernel must never carry data as fp16 denormals (use a normal-range offset such as 1024+b), citing the PyTorch note and the EXL3 proof.
      · done when: the checklist section of the handoff carries the rule with both citations and names the Octave decode V widening as the worked example of a blocked port.
      · gate: none        · inputs: `research/deep-dives/intake-20261206-dec6/w3d-harnesslens-engramedit-mi200-denormals.md` `research/deep-dives/intake-20261206-dec6/d02-octave-kv.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-root:handoffs/active/autokernel-akx-program.md` · `--approach` "The flush is documented for MI200 and was already met in the EXL3 fp16 work, but it is recorded only inside the EXL3 notes. Octave's MI300 decode kernel encodes codebook bytes as fp16 denormals, which would silently zero V on gfx90a. One paragraph in the checklist stops that class of port at review time. This is the authoring rule; the gate-side class (FTZ-MULADD) comes from AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 and the measured device behavior from MMASIM-CDNA2-MI210-EQUIV-1 and FA-VERIFY-P-TAIL-FTZ-PROBE-1. Cite them once they report." · `--acceptance` defaults to the done-when.

```text
- [ ] **AKX-NUMERIC-TIER-ELEMENT-BOUND-1** [inference] Add a per-element error bound to the numeric tier for semantics-preserving kernels (allowed error proportional to the sum of absolute terms and the accumulation length, computed in float64 per output element) with a headroom ratio in the receipt, and calibrate it with a short MI210 run that measures fp16-input MFMA accumulation error and bias against float64 on same-sign inputs for lengths 256 to 16384.
      · done when: the numeric-tier runner reports per case the worst element's error over its bound next to the existing global score, a planted one-column tail-mask fault that passes the global NMSE threshold fails the per-element bound in a test, champions pass with zero false rejects on the existing case set, and a calibration JSON from MI210 records accumulation error against length, whether the accumulator is biased toward zero, and the fitted bound constant. Stop rule: model none (op-level) · build Super-Champion 97163a1a5 · metric worst-element error over bound (must stay <= 1 for champions) · question: does a derived per-element bound catch faults the global score passes without rejecting champions · effect vs error: deterministic given the calibration constant · checkpoints: calibration run, champions replay, planted fault · stop on answer: zero false rejects and the planted fault caught · futility: if champions exceed the bound after calibration, record the measured constant and keep the global tier
      · gate: AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1        · inputs: `research/deep-dives/intake-20261206-dec6/w4a-kernelmutate-sound-oracles-addressed-memory.md` `research/deep-dives/intake-20261206-dec6/w3a-kernel-oracle-mutation-forgekernel.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/kernel_rnd/autokernel` · `--approach` "A fixed absolute or relative tolerance is either vacuous on large reductions or rejects correct low-precision kernels. The sound-oracle paper derives the allowed error from the arithmetic: it scales with the sum of absolute terms and the accumulation length, not with the result. A global NMSE dilutes a fault confined to one column. The paper does not model subnormal flush or the MI210 accumulator, hence the calibration run. The KLD threshold stays as a separate quality policy. Attach the bound to the FMA-CHAIN and FTZ-MULADD classes that AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 adds; INT-EXACT legs keep byte equality." · `--acceptance` defaults to the done-when.

### P11: Test-time-compute adoption receipt

`handoffs/active/eval-tower-program.md` · `## Track: scoring-infra-standardization` · posture `primitive-now`

- **Project decision:** Stop small-sample test-time-compute claims from driving ports or served-role changes.
- **Implementation read:** handoffs/active/eval-tower-program.md:L331; handoffs/active/speculative-decoding.md:L259 @ 5d731fe
- **Gap:** The greedy-noise receipt records device and sampling fields. It does not require paired n, an identity or rerun arm, a truncation-stratified result or wall-clock per correct answer.
- **Smallest useful step:** A receipt rule, a required-n calculator and one worked example on public traces.
- **Expected direction:** Adoption decisions that survive a rerun; no model change.
- **Conditions:** Implementation: schema, scorer and test. Probe: offline on downloaded traces. Activation: the rule applies to future adoption claims.
- **Rigor:** Deterministic infrastructure: no holdout applies. Frozen input: the public trace file with digest. Conformance: unit tests for each missing-field rejection and exact reproduction of the published counts. Denominator: all 950 traces.
- **Ledger rows:** D6-3594-00, D6-3596-00

```text
- [ ] **EV-TTC-ADOPTION-RECEIPT-1** [non-inference] Add a test-time-compute adoption rule and receipt fields to the eval tower: any loop, depth or thinking-budget adoption claim needs paired per-item outcomes on at least 400 items with an exact McNemar test and interval, a same-config rerun or identity-control arm, a both-stopped (not length-truncated) subset result, and wall-clock per correct answer; ship a required-n calculator and re-score the public looped-versus-stock trace set as the worked example.
      · done when: the receipt schema and scorer reject a claim missing any of the four fields in a unit test, the calculator returns the paired n for a given discordance rate and effect, and the worked example reproduces the public rebuttal counts (368 vs 368 solved of 475, 22 gained and 22 lost) from its traces.
      · gate: none        · inputs: `research/deep-dives/intake-20261206-dec6/d11-looped-qwen4-and-rebuttal.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/benchmark` · `--approach` "The Looped-Qwen4 claim rests on 60-problem slices where a rerun of the same config moves by several problems; the 475-problem rebuttal finds no difference and 2x the time. At the rebuttal's discordance rate about 380 paired items are needed to see +5 points at 80% power. The lane's greedy-noise receipt covers device and sampling fields, not paired n, identity arms or truncation strata." · `--acceptance` defaults to the done-when.

### P12: Qwen4 slot sampler and harness-property A/B

`handoffs/active/harness-program.md` · `## Track: qwen-chat-template-evaluation` · posture `cheap-screen-now`

- **Project decision:** Choose the default sampler and harness settings for the Qwen4 slot from our own measurements.
- **Implementation read:** handoffs/active/autopilot-program.md:L509; handoffs/active/eval-tower-program.md:L29; handoffs/active/harness-program.md:L81; handoffs/active/model-evaluation-queue.md:L233 @ 5d731fe
- **Gap:** Worker sampling is tuned for Qwen3.x (temperature 0.3). No lane measurement exists for Qwen4 sampling, the harness-sent temperature is not logged per call, and the reasoning-off template path is untested.
- **Smallest useful step:** A six-arm paired sampler A/B with a hang-rate screen, and three single-property harness arms on the existing client spike.
- **Expected direction:** Fewer hung calls and a defensible default; resolved rate must not fall.
- **Conditions:** Implementation: request-tap logging and config. Probe: after Qwen4 bring-up, in a serving window. Activation: defaults change through the orchestrator config review.
- **Rigor:** Frozen input: the pinned 198-task suite and the spike task set with digests. Baseline: the official sampler arm. Per-item output: per-attempt outcome, tokens, time. Holdout: the full suite is run only for arms that pass the 48-task hang screen. Denominator: all attempts, hangs counted as failures. Decision rule: drop arms above 10% hang rate; change default only for a gap above the stated interval.
- **Ledger rows:** D6-3599-00, D6-3600-00, D6-3611-00, D6-3622-00, D6-3622-01

```text
- [ ] **HARNESS-QWEN4-SAMPLER-AB-1** [inference] Run a paired sampler A/B on the Qwen4 slot through our own harness: temperature 1.0, 0.6 and 0.2 crossed with min_p 0 and 0.1 (top_p 0.95, top_k 20), on the pinned task suite with 3 seeded attempts per arm, after confirming the sampler the harness actually sends and probing a bare reasoning-off request against the chat template.
      · done when: a JSON receipt records the temperature seen in the request tap for a 10-turn session, the HTTP status and output of a bare reasoning-off request on the Qwen4 template, and per arm the resolved rate with a paired interval, the hang rate (call past 600 s or 30k tokens), mean output tokens and wall-clock on the same tasks, with a default sampler chosen or the official one kept. Stop rule: model Qwen4-35B-A3B Q8_0 · build the bring-up build · metric resolved rate (higher) and hang rate (lower) · question: which sampler should the Qwen4 slot default to · effect vs error: at 198 tasks x 3 attempts the interval is about +/- 6.7 points, so only gaps above about 9 points are resolved; the hang-rate contrast (about 33% vs 4%) is resolved by 48 long calls per arm · checkpoints: hang-rate screen on 48 long tasks for all 6 arms, then the full suite for the surviving arms · stop on answer: drop any arm with hang rate above 10% at the screen · futility: if the two min_p arms differ by < 3 points at 100 tasks keep min_p 0
      · gate: QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1        · inputs: `research/deep-dives/intake-20261206-dec6/d12-mubit-harness-board-sampling.md` `research/deep-dives/intake-20261206-dec6/w2e-akita-qwen4-benchmark.md` `research/deep-dives/intake-20261206-dec6/w3d-harnesslens-engramedit-mi200-denormals.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-orchestrator:src` · `--approach` "The public harness board shows one harness that hardcodes temperature 0.2 hanging on Qwen4 (16 of 48 long calls against 2 of 48 at 1.0); the official card recommends temperature 1.0 with min_p 0; a social post recommends min_p 0.05-0.15 without measurements; a blog reports a template error on a bare reasoning-off request. Lane worker sampling today is temperature 0.3 on Qwen3.x. The low-temperature arm is a known-bad control. The winning setting is the sampler the harness-adapter boxes use for any Qwen4 rollout." · `--acceptance` defaults to the done-when.

```text
- [ ] **HARNESS-QWEN4-PROPERTY-ARMS-1** [inference] Add three single-property arms to the OpenCode-versus-Pi readout on the Qwen4 slot: reasoning-content replay on or off, single string-replace edits versus multi-edit calls, and the default tool set versus a four-tool set.
      · done when: a JSON receipt holds resolved rate and tool-call validity per arm on the frozen spike tasks with 3 seeds, paired by task, and names any property that moves the resolved rate by more than 20 points for extension to at least 30 tasks. Stop rule: model Qwen4-35B-A3B Q8_0 · build as the spike · metric resolved rate and tool-call validity (higher) · question: does any single harness property matter on Qwen4 · effect vs error: 8-10 tasks x 3 seeds only resolves gaps above about 20 points · checkpoints: after each property · stop on answer: a property under 20 points is closed · futility: none
      · gate: UFH-CLIENT-SPIKE-1        · inputs: `research/deep-dives/intake-20261206-dec6/w3d-harnesslens-engramedit-mi200-denormals.md` `research/deep-dives/intake-20261206-dec6/d12-mubit-harness-board-sampling.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-orchestrator:src` · `--approach` "On the public board Qwen4's harness order barely correlates with other models' (0.05), and the harnesses differ in tool count, edit format, compaction and reasoning replay. Only the temperature effect is documented as causal there. These arms test the three properties our shell can change, on tasks the client spike already freezes." · `--acceptance` defaults to the done-when.

### P13: Recurrent-aware KV scorer replay on the hybrid 27B

`handoffs/active/long-context-program.md` · `## Track: attention-matching-kv-compaction` · posture `cheap-screen-now`

- **Project decision:** Find out whether KV compaction fails on hybrid models because of the scorer or the eviction mechanics.
- **Implementation read:** handoffs/active/long-context-program.md:L207-L212 @ 5d731fe; GateSight repo at 328b5e31ebed and KVsquared at 1d7d5bd (read in dives w2d, w3b)
- **Gap:** Expected Attention scored 1 of 32 at keep 0.8 on the hybrid 27B. The open screen separates scorer from mechanics but has no recurrent-aware scorer arm and uses uniform per-head budgets.
- **Smallest useful step:** A scorer-overlap stage on CPU, a KL screen, then keep-list injection on the 60-item harness with three arms.
- **Expected direction:** A compaction path that keeps quality on hybrids, or a clear statement that the scorer is not the cause.
- **Conditions:** Implementation: signal capture hooks and a keep-list input to the compaction call. Probe: CPU for overlap; MI210 window for the 60-item stage. Activation: none in this plan.
- **Rigor:** Frozen input: 3 saved prefixes and the 60-item set with digests; shipped estimator file digest. Baseline: Expected Attention at uniform budgets and the full cache. Per-item output: per-item scores and per-layer overlaps. Holdout: the 60 items are not used in the overlap or KL stages. Denominator: all 60 items per arm. Decision rule: within 3 items of full.
- **Ledger rows:** D6-3614-00, D6-3617-00, D6-3618-00

```text
- [ ] **KVC-GDN-SCORER-REPLAY-1** [inference] Replay the released GateSight scorer for Qwen3.8-27B against the deployed Expected-Attention scores: first compare the two scorers' keep sets on saved prefixes without evicting, then inject keep lists into the compaction path on the 60-item harness with gate-based and flat per-head budgets and an Expected-Attention arm using mass-based per-head budgets, screening each keep set by teacher-forced KL against the full cache.
      · done when: a JSON receipt holds, for 3 prefixes of 8k-32k, the top-10% and top-20% overlap and Spearman of GateSight against Expected-Attention per attention layer with random and key-norm controls, the teacher-forced KL of each keep set against the full cache, and for keep 0.8 and 0.5 the 60-item score of each arm against the full cache, with a verdict per arm: within 3 items of full, or not. Stop rule: model Qwen3.8-27B Q8_0 (signals captured in BF16 first) · build Super-Champion 97163a1a5 · metric 60-item score vs full cache (higher) · question: is the compaction failure on hybrids a scorer problem · effect vs error: the existing KEEP rule is within 3 of 60 items of full · checkpoints: overlap stage on CPU, KL screen, then keep 0.8, then 0.5 · stop on answer: any arm within 3 items at keep 0.8 proceeds to 0.5 · futility: if GateSight and Expected-Attention keep sets overlap above 0.8 at the top 20% the scorer is not the difference and the eviction stage is skipped
      · gate: EA-POOL-SCREEN        · inputs: `research/deep-dives/intake-20261206-dec6/w2d-kv2-code-gatesight-js2-code.md` `research/deep-dives/intake-20261206-dec6/w3b-gatesight-code-gating-eviction.md` `research/deep-dives/intake-20261206-dec6/d13-kv2-js2.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:src/llama-kv-compress.cpp` · `--approach` "Expected Attention scored 1 of 32 at keep 0.8 on the hybrid 27B. GateSight scores KV from three scalars per recurrent-layer head with small shipped networks (27B and Flash-Next only, trained on BF16 signals), needs no recurrent-state recompute and has a CPU path. KV2 is dense-only and would break at the first recurrent layer, so it stays a dense control at most. The replay separates a scorer failure from an eviction-mechanics failure and adds a recurrent-aware arm to the existing screen. This is the learned-prior arm that the Dec 5 attention-routing monitor waits for; report it under the same EA-POOL-SCREEN verdict." · `--acceptance` defaults to the done-when.

### P14: Qwen4 n-gram table patch overlay: general-ability check

`handoffs/active/memory-program.md` · `## Track: memory-program` · posture `cheap-screen-now`

- **Project decision:** Decide whether table-patch knowledge refresh is safe to evaluate on the Qwen4 slot.
- **Implementation read:** handoffs/active/model-evaluation-queue.md:L236 @ 5d731fe; Mubit patch files (read in dive d12)
- **Gap:** The n-gram table is host-resident and gathered at lookup, but no overlay path exists, and the patch's general-ability evidence is a 6-item suite on BF16.
- **Smallest useful step:** A lookup-time overlay plus a paired general-ability check; recall is not measured because the facts are not public.
- **Expected direction:** A reversible refresh mechanism if ability holds; a closed question if it does not.
- **Conditions:** Implementation: overlay on a lane branch cut from `champion/llama-cpp`. Probe: after Qwen4 bring-up. Activation: none; memory-lane use needs its own review.
- **Rigor:** Frozen input: patch file digest, GGUF digest, suite digests and seeds. Baseline: unpatched Q8_0. Per-item output: per-item correctness for both arms. Holdout: the instruction and code slices are separate from the 198-item suite used for the futility rule. Denominator: all items, errors counted as wrong. Decision rule: no arm loses more than 2 points and KLD within 10x of the card.
- **Ledger rows:** D6-3598-00, D6-3623-00

```text
- [ ] **MEM-QWEN4-PLE-OVERLAY-PROBE-1** [inference] Build a reversible load-time overlay for a sparse patch of Qwen4's n-gram table on the GGUF path (delta added to the gathered row at lookup, originals kept), apply the public 512-fact patch to Qwen4-35B-A3B Q8_0, and run an independent general-ability check of patched against unpatched.
      · done when: a JSON receipt confirms the GGUF row index equals the patch's global row id on 10 probed rows, gives KLD and top-token agreement of patched vs unpatched on the 10,240-token reference run for table-only, tail-only and both arms, and paired McNemar results on the pinned 198-item suite plus an instruction-following slice (n >= 200) and a code slice (n >= 100) with the same seeds, with a verdict: overlay is safe to evaluate further, or not. Stop rule: model Qwen4-35B-A3B Q8_0 · build the bring-up build plus the overlay · metric paired accuracy difference and KLD (lower is safer) · question: does the patch leave general ability intact on our quantized model · effect vs error: n=198 paired resolves a loss of about 5 points; the card reports off-topic KL median 0.00475 · checkpoints: row-index check, KLD run, then the paired suites · stop on answer: no arm loses more than 2 points and KLD median within 10x of the card · futility: any arm losing more than 2 points on the 198-item suite stops
      · gate: QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1        · inputs: `research/deep-dives/intake-20261206-dec6/d12-mubit-harness-board-sampling.md` `research/deep-dives/intake-20261206-dec6/w3d-harnesslens-engramedit-mi200-denormals.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:src/models/qwen4exp.cpp` · `--approach` "The patch is 6,144 table rows plus four dense deltas on layers 36-39, so the card's 100% recall is not table-only; the author states 92% for the table alone. The retention suite on the card is 6 items. EngramEdit shows table-only edits at scale on another model with 100-item checks. The table is already host-resident in our stack, so a lookup-time overlay needs no requantization. The 512 facts are not public, so recall is not measured here; this box answers only whether general ability holds. Whether the table lives on the host or in HBM is decided by the all-HBM ablation in the bring-up box; build the overlay for whichever location that ablation picks." · `--acceptance` defaults to the done-when.

## Dec 5 packets in detail (P15 to P19)

Box text is the Dec 5 plan's, with the changes noted under each box.

### P15: Harness adapters (note 12): adopt-first audit, pilot preflight, synchronous local pilot

Primary owner `handoffs/active/harness-program.md`

- **Project decision:** Whether epyc-root builds harness adapters in-house, and on what loop, before any Qwen4 RL.
- **Conditions:** Implementation and isolated probes are permitted now on experimental branches, isolated venvs and scratch; nothing touches the frozen v11 kernel store or the live stack; production activation of any result needs its own promotion/approval path. Holds respected: op-ak-hold and dispatch holds are launch-only, so boxes are allowed.
- **Ledger rows:** D5-W1D-02, D5-W1E-01, D5-W1E-02, D5-W1E-03, D5-W1E-04, D5-W1F-05, D5-W2C-04, D5-W3B-03, D5-W3B-05, D5-W4A-02, D5-OP-D4

`handoffs/active/harness-program.md` · `## Track: opencode-shell-integration`

```text
- [ ] **HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1** [non-inference] Audit the published harness-adapter artifacts before any adopt decision: from the HF file listings record size, sha256, base model and LoRA config for the Inkling-2-Mini pi/Hermes/Codex `-GGUF` repos (merged Q8_0 + F16 LoRA; resolve the codex card's ~28 GB Q8_0 claim, which is implausible for the base model) and for the Qwen4 `harness-hub/harness-adapters-checkpoints` bucket, and emit an adopt-candidate table for `HARNESS-ADAPTER-MERGE-EVAL-1` (`intake-3521`, `intake-3522`, `intake-3523`, `intake-3542`).
      · done when: A JSON table lists every published adapter artifact with size, sha256, base model id, LoRA rank/targets and a go/no-go for the offline merge path, and the codex GGUF Q8_0 size is resolved from the HF file listing.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w1d-qwen4-inkling-harness-adapters.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/benchmark/harness_adapter_merge_eval.py` · `--approach` "Read HF repo/bucket file listings only (no weight download); record artifact metadata; mark each artifact adopt-candidate or not for the existing merge-eval path." · `--acceptance` defaults to the done-when.
- **Changed from the Dec 5 text:** nothing.

`handoffs/active/harness-program.md` · `## Track: opencode-shell-integration`

```text
- [ ] **HARNESS-ADAPTER-PILOT-PREFLIGHT-1** [inference] Preflight the local harness-adapter pilot on our stack before any RL step: (a) a <=2B model (LFM3-1.7B class) loads on an experimental llama.cpp CPU build and in an isolated ROCm PyTorch + PEFT venv on the MI210 (no FP8); (b) llama-server returns exact token ids and per-token logprobs (`n_probs`, `return_tokens`, `post_sampling_probs`) written in TrainingTrace shape (prompt/completion token ids, per-token logprobs, loss mask); (c) measure the llama.cpp-CPU vs MI210-PyTorch rescoring logprob drift with the same LoRA on >=20 fixed prompts; (d) time the per-update adapter delivery path (llama-server restart with a `convert_lora_to_gguf.py` LoRA, or offline merge), since llama-server has no load-by-path endpoint (`intake-3568`, `intake-3551`, `intake-3564`, `intake-3525`).
      · done when: A preflight JSON records load success on both devices, a TrainingTrace sample with token ids and logprobs, the per-token |dlogp| drift distribution (mean, p99, max) on >=20 fixed prompts with a complete denominator, and the measured seconds per adapter update for the chosen delivery path. Stop rule: stop-on-answer when the preflight JSON is complete on both devices; stop-on-futility if the model cannot load on either device or llama-server cannot return token ids with logprobs; no training step runs in this box.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w4a-no-nccl-lora-and-delta-weight-sync.md` `research/deep-dives/intake-20261205-dec5/w2c-asyncgrpo-rollout-allocation-notes.md` `research/deep-dives/intake-20261205-dec5/w1e-local-adapter-pilot-evidence.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/benchmark/ epyc-orchestrator:src/` · `--approach` "Use an experimental llama.cpp CPU build (never the frozen v11 store) and an isolated ROCm venv; capture rollouts in TrainingTrace shape; rescore the same tokens on the MI210; report drift and adapter-swap time; stop before any training step." · `--acceptance` defaults to the done-when.
- **Changed from the Dec 5 text:** brief `--where` reduced to plain repo paths (a parenthetical suffix does not parse); stop rule added (audit).

`handoffs/active/harness-program.md` · `## Track: opencode-shell-integration`

```text
- [ ] **HARNESS-ADAPTER-LOCAL-PILOT-1** [inference] Run the local harness-adapter pilot as a synchronous GRPO loop (not TRL AsyncGRPO, which is vLLM-only): <=2B model on the orchestrator harness, 30 admissible training tasks screened to drop base pass-rate 0 or 1, groups of 8, temperature-only sampling, LoRA r=32, rollouts on EPYC llama.cpp and trainer-side rescoring on the MI210, per-rollout logging of task/success/completion tokens/wall time; read out on a 150-task paired held-out set with a bootstrap CI and project a Qwen4 own-harness 120-step run at the measured agentic-depth throughput (`intake-3524`, `intake-3525`, `intake-3528`, `intake-3553`, `intake-3563`).
      · done when: A pilot JSON records the paired held-out pass@1 with 95% CI, tokens and tool calls per commonly solved task, the complete denominator, measured seconds per step, and the projected Qwen4 120-step wall time, with the go/no-go computed by the approved rule: go only if the point estimate is >= +10 pp and the paired-CI lower bound is >= +5 pp on the 150 held-out tasks. Stop rule: stop-on-answer at the 150-task readout; stop-on-futility if fewer than 30 training tasks survive the base pass-rate screen. Build: experimental llama.cpp CPU build with a Q8_0 GGUF of the pilot model.
      · gate: HARNESS-ADAPTER-PILOT-PREFLIGHT-1        · inputs: `research/deep-dives/intake-20261205-dec5/w1e-local-adapter-pilot-evidence.md` `research/deep-dives/intake-20261205-dec5/w1d-qwen4-inkling-harness-adapters.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/benchmark/ epyc-orchestrator:src/` · `--approach` "Synchronous GRPO with trainer-side rescoring; screen tasks by base pass rate; temperature-only sampling; 150-task paired held-out readout; apply the approved go rule (>= +10 pp and paired-CI low >= +5 pp); hold the sampler and harness properties fixed across arms; never Qwen4 RL inside this box." · `--acceptance` defaults to the done-when.
- **Changed from the Dec 5 text:** D3 go rule written into the done-when; stop rule and build identity added (audit).

`handoffs/active/harness-program.md` · `## Track: opencode-shell-integration`

```text
- [ ] **HARNESS-ADAPTER-QWEN4-OWN-RL-EXPLORE-1** [inference] Scope an own-harness Qwen4-35B-A3B RL adapter run (QLoRA, PLE on host, the pilot's synchronous loop) and project its 120-step wall time from the pilot's measured seconds-per-step.
      · done when: A feasibility note with the measured per-step time and the projected 120-step wall time is recorded in the handoff. Stop rule: stop-on-answer when the projection is recorded; stop-on-futility if the projected 120-step wall time exceeds two weeks, in which case no run is scoped. Build: the Qwen4-35B-A3B Q8_0 serving build timed in SPEC-NP-ONOFF-CURVE-1.
      · gate: HARNESS-ADAPTER-LOCAL-PILOT-1        · inputs: `research/deep-dives/intake-20261205-dec5/w1e-local-adapter-pilot-evidence.md` `research/deep-dives/intake-20261205-dec5/w1d-qwen4-inkling-harness-adapters.md`
      · NEEDS-OWNER: operator-filed exploratory box (decision D4); assign an owner before it starts.
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/benchmark/ epyc-orchestrator:src/` · `--approach` "Projection only: take seconds-per-step from the pilot, the Qwen4 rollout rate at 32K from the np curve (SPEC-NP-ONOFF-CURVE-1) and the sampler from HARNESS-QWEN4-SAMPLER-AB-1; no Qwen4 training step in this box." · `--acceptance` defaults to the done-when. · filed with `--needs-owner`
- **Changed from the Dec 5 text:** new box per operator decision D4; filed with `--needs-owner`.

### P16: Dashboard Figure-3 strip (note 1): exporter drift fix, trace receipts, measured chain_timeline

Primary owner `handoffs/active/engineering-hygiene-backlog.md`

- **Project decision:** How the kernel dashboard shows launch-count/fusion levers without inventing gap or prologue bars.
- **Conditions:** Implementation and isolated probes are permitted now on experimental branches, isolated venvs and scratch; nothing touches the frozen v11 kernel store or the live stack; production activation of any result needs its own promotion/approval path. Holds respected: op-ak-hold and dispatch holds are launch-only, so boxes are allowed.
- **Ledger rows:** D5-W1A-01, D5-W1A-02, D5-W2A-01, D5-INT-02

`handoffs/active/engineering-hygiene-backlog.md` · `## Track: amd-ai-lab-website-publication`

```text
- [ ] **AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1** [non-inference] Fix the AMD AI Lab exporter drift before adding any lever field: `data/serving_scoreboard.json` holds 8 levers / 6 eras while the hand-mirrored `dashboard/static/amd-ai-lab/data/catalog.json` holds 28 / 12, so running `scripts/dashboard/export_amd_ai_lab.py` today drops 20 levers; back-fill the scoreboard from the catalog (the scoreboard stays the single source) and add a test that fails when export would change the lever or era count.
      · done when: Running export_amd_ai_lab.py reproduces catalog.json with 28 levers and 12 eras (no lever lost), and a new test fails on any lever/era count drift between data/serving_scoreboard.json and the exported catalog.
      · gate: none        · inputs: `scripts/dashboard/export_amd_ai_lab.py` `data/serving_scoreboard.json` `dashboard/static/amd-ai-lab/data/catalog.json`
```
- **Brief (`--brief-author intake`):** `--where epyc-root:data/serving_scoreboard.json epyc-root:scripts/dashboard/export_amd_ai_lab.py epyc-root:scripts/dashboard/tests/` · `--approach` "Diff catalog levers/eras against the scoreboard, back-fill the 20 missing levers and 6 eras into the scoreboard, re-export, and add a count-drift test." · `--acceptance` defaults to the done-when.
- **Changed from the Dec 5 text:** nothing.

`handoffs/active/engineering-hygiene-backlog.md` · `## Track: amd-ai-lab-website-publication`

```text
- [ ] **AMD-AI-LAB-TRACE-RECEIPTS-1** [non-inference] Preserve the per-dispatch rocprofv3 traces behind launch-count lever rows before scratch cleanup deletes them: compress and sha256 the before/after `kernel_trace.csv` pairs (the 89 under `/mnt/raid0/llm/tmp/s1-q4-fuse/` and `/mnt/raid0/llm/tmp/c26-campaign-20261130/w5_ink2_trace_{off,on}`) into an `epyc-inference-research` retained-raw path keyed by commit SHA, and record which lever rows have a complete before/after pair (`intake-3513`).
      · done when: A committed receipt in epyc-inference-research lists every preserved trace with commit SHA, sha256 and lever row, and names the lever rows that have a complete before/after pair.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w1a-vllm-qwen4-pdl-mtp.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:data/` · `--approach` "Copy, compress and hash the scratch traces keyed by commit SHA (not wave label); write one receipt JSON; no new profiling runs in this box." · `--acceptance` defaults to the done-when.
- **Changed from the Dec 5 text:** brief `--where` reduced to plain repo paths (a parenthetical suffix does not parse).

`handoffs/active/engineering-hygiene-backlog.md` · `## Track: amd-ai-lab-website-publication`

```text
- [ ] **AMD-AI-LAB-CHAIN-TIMELINE-1** [non-inference] Add an optional `levers[].chain_timeline` (schema `amd-ai-lab.chain_timeline.v1`: unit us, window decode_token or moe_block, before/after commit, launches, span_us, kernels with start_us and dur_us, saved_us, n_windows) to `data/serving_scoreboard.json` and render it in `app.js` as a static two-lane SVG strip in Figure 3's visual form only: measured durations with n and the saved bracket, NO launch-gap or prologue bars (not observable on gfx90a), seeded from preserved traces (`intake-3513`, `intake-3547`).
      · done when: At least one lever row (Wave 5 Ink2) renders a before/after strip whose saved_us equals the row's measured GPU-ms delta from its preserved trace pair, the export round-trips through export_amd_ai_lab.py, and no strip contains gap or prologue segments.
      · gate: AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1, AMD-AI-LAB-TRACE-RECEIPTS-1        · inputs: `research/deep-dives/intake-20261205-dec5/w1a-vllm-qwen4-pdl-mtp.md` `research/deep-dives/intake-20261205-dec5/w2a-pdl-figure-hip-vocabsplit.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-root:data/serving_scoreboard.json epyc-root:dashboard/static/amd-ai-lab/app.js epyc-root:scripts/dashboard/export_amd_ai_lab.py` · `--approach` "Add the optional field to the scoreboard (internal trace paths under `internal`, stripped on export); render a static SVG under the lever row; measured values only." · `--acceptance` defaults to the done-when.
- **Changed from the Dec 5 text:** nothing.

### P17: Research-intake validator defect: anchor-mark orphan lines + regression test

Primary owner `handoffs/active/engineering-hygiene-backlog.md`

- **Project decision:** Whether the anchor gate can be run on the full index without corrupting it.
- **Conditions:** Implementation and isolated probes are permitted now on experimental branches, isolated venvs and scratch; nothing touches the frozen v11 kernel store or the live stack; production activation of any result needs its own promotion/approval path. Holds respected: op-ak-hold and dispatch holds are launch-only, so boxes are allowed.
- **Ledger rows:** D5-INT-01

`handoffs/active/engineering-hygiene-backlog.md` · `## Track: repo-readiness-scorer`

```text
- [ ] **INTAKE-ANCHOR-MARK-ORPHAN-FIX-1** [non-inference] Fix `write_anchor_marks` in `.claude/skills/research-intake/scripts/validate_intake.py` (L847-874): when the line after `quote_sha256` is a block-style `anchor_mark:` it deletes only that line and leaves the three child lines, corrupting the index YAML (733 pre-existing marks were hit by a full `--check-anchors --write-marks` run on 2026-12-05); also delete the more-indented child lines, add a regression test with a block-style mark, and memoise `machine_anchor._extract_text` plus the quadratic quote_sha256 back-fill so a full check stops taking about 35 minutes.
      · done when: A new test in test_anchor_gates.py writes marks over a block-style anchor_mark and the result parses with zero duplicate keys and no orphan lines, and a full --check-anchors --write-marks run on a copy of research/intake_index.yaml leaves validate_intake.sh at exit 0 with no line changes outside the rewritten marks.
      · gate: none        · inputs: `.claude/skills/research-intake/scripts/validate_intake.py` `.claude/skills/research-intake/scripts/tests/test_anchor_gates.py`
```
- **Brief (`--brief-author intake`):** `--where epyc-root:.claude/skills/research-intake/scripts/validate_intake.py::write_anchor_marks epyc-root:.claude/skills/research-intake/scripts/tests/test_anchor_gates.py` · `--approach` "Delete block-style mark children (more-indented lines) before inserting the flow-style mark; add a regression fixture; memoise extraction per raw artifact and index the sha back-fill by (entry, index)." · `--acceptance` defaults to the done-when. · `--new-test .claude/skills/research-intake/scripts/tests/test_anchor_gates.py`
- **Changed from the Dec 5 text:** nothing.

### P18: Determinism and numerics receipts on both devices (CPU logit hash, CPU split-KV, AK numeric classes, MMA-Sim, verify-attention FTZ)

Primary owner `handoffs/active/cpu-decode-roofline-program.md`

- **Project decision:** What a bit-exact receipt can mean on Zen 5 (thread count) and on gfx90a (MFMA rounding/flush), and which gates are meaningful.
- **Conditions:** Implementation and isolated probes are permitted now on experimental branches, isolated venvs and scratch; nothing touches the frozen v11 kernel store or the live stack; production activation of any result needs its own promotion/approval path. Holds respected: op-ak-hold and dispatch holds are launch-only, so boxes are allowed.
- **Ledger rows:** D5-W1C-01, D5-W1C-02, D5-W1I-01, D5-W2B-01, D5-W2B-02, D5-W3A-03, D5-W3A-05, D5-W3B-01, D5-W3B-02, D5-W4B-01, D5-W4B-02, D5-W4B-03, D5-W4B-04, D5-W5A-01, D5-W5A-02

`handoffs/active/cpu-decode-roofline-program.md` · `## Track: cpu-decode-roofline-program`

```text
- [ ] **CPU-LOGIT-HASH-DETERMINISM-PROBE-1** [inference] Build and run a full-logit hash determinism probe on an experimental CPU build (never the frozen v11 store), in the shape of Vosti's harness: >=20 seeded token-id prompts with kv below and at/above 512, greedy, sha256 of every float32 logits row compared across nth 24/48/96, two ubatch sizes, cold vs prefix-cache-warm and FA split-KV on/off, with witnesses or INVALID; log the top1-top2 margin at every mismatching step; plus a unit test pinning bitwise equality of the Q8_0 x86 vec_dot variants nth can select (`intake-3517`, `intake-3550`, `intake-3561`, `intake-3560`).
      · done when: A probe JSON reports matched/total row hashes per relation and nth with INVALID witnesses counted, top1-top2 margins at mismatches, and a verdict on whether split-KV makes bytes nth-dependent at kv>=512; the Q8_0 vec_dot variant test passes or names the diverging variant. Stop rule: stop-on-answer at the first mismatch family (confirms thread-count dependence) or at all-match with kv>=512 (overturns the code reading); stop-on-futility if logits rows cannot be dumped without changing the measured path.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w1c-llmasm-qwen4-determinism.md` `research/deep-dives/intake-20261205-dec5/w2b-vosti-racer.md` `research/deep-dives/intake-20261205-dec5/w3b-vosti-code-margingate-asyncrl-ga.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:ggml/src/ggml-cpu/ops.cpp epyc-inference-research:scripts/benchmark/` · `--approach` "Use llama-server or llama-cli logits dumps on one CPU quarter slice; hash full rows; stop on the first mismatch family (confirms) or all-match at kv>=512 (overturns the code-read finding)." · `--acceptance` defaults to the done-when.
- **Changed from the Dec 5 text:** brief `--where` reduced to plain repo paths (a parenthetical suffix does not parse); stop rule added (audit).

`handoffs/active/cpu-decode-roofline-program.md` · `## Track: cpu-decode-roofline-program`

```text
- [ ] **CPU-FA-SPLITKV-NTH-INVARIANT-1** [non-inference] If the determinism probe confirms nth-dependent bytes, prototype an nth-independent CPU flash-attention split-KV on a lane branch cut from `champion/llama-cpp`, entering the candidate only by a merge into `champion/llama-cpp` (which resets its gates): a fixed chunk count (for example 192, divisible by 24/48/96) or fixed chunk length merged in chunk order, replacing `ceil(kv_active/nth)` (`ops.cpp:14105 @ 32a68f0`), gated by identical logits md5 at 24T/48T/96T and decode within -1% of the current split-KV (`intake-3517`).
      · done when: On the lane branch, logits md5 is identical at 24T/48T/96T on a d32k case and an MTP verify case, test-fa-rowexact passes, and tg is within -1% of the current split-KV per lane (ABBA n>=3), or the box closes with the probe's all-match verdict.
      · gate: CPU-LOGIT-HASH-DETERMINISM-PROBE-1        · inputs: `research/deep-dives/intake-20261205-dec5/w1c-llmasm-qwen4-determinism.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:ggml/src/ggml-cpu/ops.cpp` · `--approach` "Fix the split count independent of nth, merge in chunk order, gate on cross-nth md5 identity then speed parity; never touch the frozen store. Work on a lane branch cut from champion/llama-cpp; it enters the candidate only by a merge, which resets the gates." · `--acceptance` defaults to the done-when.
- **Changed from the Dec 5 text:** brief `--where` reduced to plain repo paths (a parenthetical suffix does not parse); correction 1: lane branch off `champion/llama-cpp`.

`handoffs/active/autokernel-akx-program.md` · `## Track: autokernel-cross-workload-keep-gate`

```text
- [ ] **AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1** [non-inference] Extend the AK keep gate around `AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1` (L49) with: a numeric-class column per touched HIP op leg (INT-EXACT bit-exact vs CPU; FMA-CHAIN bit-exact only vs matched-order reference; FTZ-MULADD for gfx90a f16/bf16 MFMA, bit-exact vs a pinned GPU config plus a flush-aware CPU envelope, per `intake-3570`/`intake-3572`); TensorLean trigger shapes (2^31 offsets, num_splits==1 with NaN-poisoned outputs, zero-length, leading -inf rows, seqused-only varlen); Racer canaries (poison-fill, red zones, boundary values, an eps mutation the tolerance must reject); a cross-config reduction-order canary with every product and C value >=2^-126 including the bf16 vs bf16_1k switch; a Dirigo-style output-location canary; and an offline count of dequantized values below 2^-14 for `AKX-ALL-31.QDEC` (`intake-3518`, `intake-3554`, `intake-3559`, `intake-3562`).
      · done when: The keep-gate report carries a numeric class for every touched op leg, every new canary catches its seeded fault, current champions show zero false positives within the stated runtime budget, and the QDEC sub-2^-14 count is recorded per served quant type.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w1i-tensorlean-repo-constellation-platos.md` `research/deep-dives/intake-20261205-dec5/w3a-hip-launch-bitwise-equivalence.md` `research/deep-dives/intake-20261205-dec5/w4b-mfma-bit-accurate-models.md` `research/deep-dives/intake-20261205-dec5/w5a-amd-matrix-core-models.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:tests/test-backend-ops.cpp epyc-inference-research:scripts/autokernel/` · `--approach` "Add canary cases and a numeric-class column to the existing keep-gate runner; prove each canary with a seeded fault; keep FTZ-safe probe magnitudes on gfx90a." · `--acceptance` defaults to the done-when.
- **Changed from the Dec 5 text:** brief `--where` reduced to plain repo paths (a parenthetical suffix does not parse).

`handoffs/active/autokernel-akx-program.md` · `## Track: autokernel-cross-workload-keep-gate`

```text
- [ ] **MMASIM-CDNA2-MI210-EQUIV-1** [inference] Read, then run, MMA-Sim's CDNA2 equivalence test on the MI210 in an isolated venv (ROCm PyTorch >=2.9, ninja, mmasim 2.1.2, mmasim-kernels; MIT): `tests/equivalence/test_amd_cdna2.py` with trials raised to about 10,000 plus FTZ-boundary vectors, to confirm MI210 numerics equal the modelled CDNA2 MFMA behaviour; if it passes, adopt MMA-Sim as the CPU-side oracle for the FTZ-MULADD keep-gate leg (`intake-3570`, `intake-3573`).
      · done when: A receipt records the per-instruction pass/fail of the CDNA2 equivalence test on the MI210 with trial counts and the added FTZ-boundary vectors, and states whether MMA-Sim is adopted as the keep-gate oracle. Stop rule: stop-on-answer at the first completed pass or fail per instruction; stop-on-futility if no ROCm PyTorch wheel can drive the MI210 under the installed ROCm 6.2 driver. Scope: instruction-level numerics that the fp16 kernels of Qwen3.8-27B and Qwen4-35B-A3B depend on; no LLM is loaded.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w4b-mfma-bit-accurate-models.md` `research/deep-dives/intake-20261205-dec5/w5a-amd-matrix-core-models.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/autokernel/` · `--approach` "Read the repo first (never execute unread code); isolated venv; one granted MI210 slot; stop on answer (pass or fail)." · `--acceptance` defaults to the done-when.
- **Changed from the Dec 5 text:** brief `--where` reduced to plain repo paths (a parenthetical suffix does not parse); stop rule and scope added (audit).

`handoffs/active/kernel-champion-and-promotion.md` · `## Track: autokernel-champion-aggregate`

```text
- [ ] **FA-VERIFY-P-TAIL-FTZ-PROBE-1** [inference] Probe the suspected softmax-tail flush bias in the default v11 HIP verify attention (fattn-gqa-verify RF7, PREC=0 stores p as fp16 for the P*V MFMA while the row sum adds fp32 p; `fattn-gqa-verify.cu:L250-252, L305 @ 32a68f0`): gate 1 CPU-only on recorded 32K/128K Q*K logits computes the fraction of each row sum from p < 2^-14; gate 2 (one GPU op case) runs only if the median fraction is >=1e-4 and compares PREC=0 vs PREC=1 vs CPU; gate 3 (KLD at 32K) only if gate 2 exceeds the A/A floor (`intake-3570`).
      · done when: A probe JSON reports the gate-1 per-row dropped fraction distribution and either a futility stop (median fraction < 1e-6) or the gate-2 signed relative error of |O| for PREC=0 vs PREC=1 vs CPU, with the gate-3 KLD only if gate 2 exceeds the A/A floor. Recorded logits come from the served Qwen3.8-27B Q8_0 verify path.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w4b-mfma-bit-accurate-models.md` `research/deep-dives/intake-20261206-dec6/w3d-harnesslens-engramedit-mi200-denormals.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:ggml/src/ggml-cuda/fattn-gqa-verify.cu epyc-inference-research:scripts/benchmark/` · `--approach` "Gate ladder: CPU-only fraction first, one GPU op case second, KLD last; never change the frozen store; the GGML_HIP_VATTN_RF7_PREC knob is the existing remedy if the bias is real." · `--acceptance` defaults to the done-when.
- **Changed from the Dec 5 text:** brief `--where` reduced to plain repo paths (a parenthetical suffix does not parse); model identity added (audit); input added: the Dec 6 dive on the PyTorch MI200 denormal note, which documents the same flush independently.

### P19: Qwen4 / MoE decode-path items from the dives (PR #33702 port, CPU verify-sampler timing, hyper-connection fusion sizing, top-r KLD probe)

Primary owner `handoffs/active/model-evaluation-queue.md`

- **Project decision:** Which dive-verified decode levers enter the Qwen4 MI210/CPU and MoE lanes, each behind its own cheap gate.
- **Conditions:** Implementation and isolated probes are permitted now on experimental branches, isolated venvs and scratch; nothing touches the frozen v11 kernel store or the live stack; production activation of any result needs its own promotion/approval path. Holds respected: op-ak-hold and dispatch holds are launch-only, so boxes are allowed.
- **Ledger rows:** D5-W1A-04, D5-W1A-07, D5-W1G-01, D5-W2A-02

`handoffs/active/kernel-champion-and-promotion.md` · `## Track: autokernel-champion-aggregate`

```text
- [ ] **QWEN4-HC-CHAIN-FUSION-SIZING-1** [non-inference] Size the gfx90a substitute for PDL on the Qwen4 hyper-connection chain (combine+norm, down+SiLU, up+gate mix, router GEMM): microbenchmark a two-kernel dependent chain vs the fused kernel under HIP-graph replay to get the per-boundary cost in us, and in the fused or persistent kernel issue the next stage's weight loads before the barrier; ROCm 6.2 has no programmatic-launch attribute, so fusion or persistent-kernel prefetch is the only route (`intake-3513`, `intake-3567`).
      · done when: A microbench JSON reports the per-boundary cost in us with n on the MI210, and the box closes at the first gate if that cost is below 1 us; otherwise it names the fused/prefetch prototype result against the current chain.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w1a-vllm-qwen4-pdl-mtp.md` `research/deep-dives/intake-20261205-dec5/w3a-hip-launch-bitwise-equivalence.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:ggml/src/ggml-cuda/ epyc-inference-research:scripts/kernel_rnd/` · `--approach` "Cheap gate first: measure per-boundary cost under graph replay; only above 1 us try the fused/persistent prefetch variant under the AK keep rule." · `--acceptance` defaults to the done-when.
- **Changed from the Dec 5 text:** brief `--where` reduced to plain repo paths (a parenthetical suffix does not parse).

`handoffs/active/model-evaluation-queue.md` · `## Track: qwen-mtp-llamacpp-port`

```text
- [ ] **QWEN4-MTP-EHPROJ-PR33702-PORT-1** [non-inference] Forward-port llama.cpp PR #33702 (merge `a105b1924`; the MTP eh_proj input becomes one 2D matmul in `src/models/qwen4exp.cpp`, model-graph code only) as one commit on a lane branch cut from `champion/llama-cpp`, entering the candidate only by a merge into `champion/llama-cpp` (which resets its gates); v11, v12-unified and the S1 hip-fuse branch all lack it (`intake-3520`).
      · done when: The commit is on the lane branch cut from `champion/llama-cpp`, test-llama-archs for qwen4exp passes on CPU and the HIP build, greedy text with MTP on is identical before and after, and pp2048 with MTP on vs off is recorded on the MI210 and CPU 24T.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w1a-vllm-qwen4-pdl-mtp.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:src/models/qwen4exp.cpp` · `--approach` "Cherry-pick one feature per commit with its test; verify identical greedy text; record prefill with MTP on/off; no production change. Work on a lane branch cut from champion/llama-cpp; it enters the candidate only by a merge, which resets the gates." · `--acceptance` defaults to the done-when.
- **Changed from the Dec 5 text:** brief `--where` reduced to plain repo paths (a parenthetical suffix does not parse); correction 1: lane branch off `champion/llama-cpp`.

`handoffs/active/speculative-decoding.md` · `## Track: speculative-decoding-mtp-refresh`

```text
- [ ] **SPEC-VERIFY-CPU-SAMPLER-TIMING-1** [inference] Time the served verify sampler, which runs on the CPU in llama-server v11 (`server-context.cpp:2877`; only the draft top-k(10) is offloaded, `speculative.cpp:905-912 @ 32a68f07a`): full CPU sampler step at verify batch n_max+1 (T 1.0, top-k 20, top-p 0.95) on Qwen3.8-27B+DFlash2 np1 (MI210) and Qwen3.6-35B-A3B MTP (CPU 24T), plus logits device-to-host bytes and us per step from an existing trace; fold the result into `SPEC-GRAM.1` part (1) (`intake-3548`).
      · done when: A timing JSON reports sampler us and logits D2H us per verify step as a percentage of step time for both configurations with n stated, and closes as knowledge-only if the total is below 1% of the step. Stop rule: stop-on-answer when both configurations have a timing with n stated; stop-on-futility is the under-1% close.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w2a-pdl-figure-hip-vocabsplit.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:tools/server/server-context.cpp epyc-inference-research:scripts/benchmark/` · `--approach` "Instrument or trace the existing served path; no kernel change; stop rule <1% closes; a GPU exact-sampler port stays a monitor until >=3%." · `--acceptance` defaults to the done-when.
- **Changed from the Dec 5 text:** brief `--where` reduced to plain repo paths (a parenthetical suffix does not parse); stop rule added (audit).

`handoffs/active/cpu-decode-roofline-program.md` · `## Track: moe-routing-tap-and-locality-measurement`

```text
- [ ] **MOE-TOPR-CORRECTION-KLD-PROBE-1** [inference] Run the offline CPU-only top-r expert-correction KLD probe on Qwen3.6-35B-A3B (no MI210 grant): base arm = a Q2-class routed-expert copy, high arm = Q4_K_M and Q8_0, masked so the router's top-r experts (r=0,1,2,3, plus a score-threshold arm) take the high copy; KLD on a fixed 10,240-token corpus against the A/A floor (`intake-3515`, `intake-3543`).
      · done when: A KLD JSON reports r=0..3 and the threshold arm against the A/A floor with a stop-on-answer if r=3 KLD <= 0.4x the r=0 KLD and a stop-on-futility at the 5,120-token look if r=3 gives under 25% relative reduction.
      · gate: none        · inputs: `research/deep-dives/intake-20261205-dec5/w1b-moe-expert-correction.md` `research/deep-dives/intake-20261205-dec5/w1g-moe-residual-offload-literature.md`
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:ggml/src/ggml-cpu/ epyc-inference-research:scripts/benchmark/` · `--approach` "CPU-only masked double mul_mat_id; fixed corpus; A/A floor first; no hybrid MI210 build unless this passes." · `--acceptance` defaults to the done-when.
- **Changed from the Dec 5 text:** brief `--where` reduced to plain repo paths (a parenthetical suffix does not parse).

## Monitors and knowledge closures

No checkbox and no index next action is filed for these.

| Packet | Trigger or retained use | Why no task now |
|---|---|---|
| M1 | the offline quality check passes at fewer bytes and the share receipt shows attention at or above 15% of step time at d128k, or a served context no longer fits in 64 GB; the row-invariance check is triggered by any multi-slot output mismatch report. | The immediate useful step is the measurement pair in the kv packet; a port before those numbers would be built on random-data quality only. |
| M2 | a decision to quantize Qwen4 to EXL3 in-house (quantizer port), a same-corpus BF16 reference for the SAGE packs (KLD), the one-tensor refit clearing 3% (scale-search methods), or 20 scored recipe candidates existing (proxy search). | The cheap deciding steps are already boxes in the recipe packet and the fixture packet; the rest has no consumer until one of those triggers fires. The quantizer port is not blocked by upstream: it is unfunded until the lane needs its own EXL3 quant. |
| M3 | a paired large-n result meeting the adoption receipt (loop port); the lm_head or draft-step share receipt showing the drafter above 10% of step time (precision A/B); the context-rows A/B passing (copy-draft diagnostic); agent prompts under 2k tokens becoming a served workload (Spancast); a funded DFlash2 retrain (acceptance-aligned recipe); a Qwen MTP checkpoint with a trimmed head appearing (d2t producer). | Each item's deciding measurement is already a box in another packet or depends on an external artifact; none is blocked only by upstream inaction. |
| M4 | the score being used to rank prefill GEMM candidates, or autonomous search resuming. | Search loops are retired, so no keep is produced that these fields could change; the hardening boxes cover what protects today's manual A/Bs. |
| M5 | a new board release with Qwen4 re-runs or per-harness sampler disclosures. | Our own A/B is the immediate step; the board is context. |
| M6 | the authors releasing the fact set, or the overlay probe passing its ability check; the recall check must then score full answers, at least two unseen paraphrases per fact and a same-relation control set. | Recall cannot be measured without the facts; the ability check is the step that can run now and is a box. |
| M7 | orchestrator traffic showing sustained queueing beyond the slot count. | At np<=8 decode latency dominates; no queue exists to reorder. |
| M8 | the next expert-cache policy replay being scheduled. | Adding an arm is only useful inside a replay that is already running. |
| M9 | Qwen4 CPU bring-up showing table gather or page faults above 2% of step time; or the byte-exactness test finding a divergence (then compile llm.asm as the reference). | Bring-up has to produce the profile first. |
| M10 | the scorer replay reaching within 3 items of the full cache at keep 0.8 (fused extraction, Qwen4 estimator), or a dense model entering the lineup (KV2 replay). | The replay box decides whether any of this is worth doing. |
| M11 | Harness-adapter ecosystem triggers (Qwen4 adapter evals, async sync contract, allocation, full-weight sync): None now; Reopen when harness-hub publishes Qwen4 adapter checkpoints with evals (then extend the merge-eval path), or when HARNESS-ADAPTER-LOCAL-PILOT-1 passes its go rule (then build the file-based adapter-sync shim or an Atropos-style loop), or when a full-weight RL run is proposed. | Every row depends on an external release or on the pilot result; nothing useful can run before either. |
| M12 | MoE hybrid MI210+EPYC expert-correction follow-ons: None now; Reopen only if MOE-TOPR-CORRECTION-KLD-PROBE-1 reaches its stop-on-answer (r=3 KLD <= 0.4x r=0). | Qwen3.6/Qwen4-35B-A3B already fit the MI210 at Q8_0 and DS41F has no resident low-bit base that fits; the GPU hand-off work is only worth building if the CPU-only KLD probe shows the correction recovers quality. |
| M13 | Attention routing / head-importance probes for KV compaction (Ark, retrieval-aware distillation, G&A heads): None now; Reopen when EA-POOL-SCREEN files a 'scoring' verdict (then one learned or head-ablation prior arm), or when goombalab/ark publishes kernel code (then read the decode kernels once). | Ark is trained from scratch with no conversion experiment and its repo is empty; head-ablation priors only matter once the existing Expected Attention screen says scoring helps. |
| M14 | Kernel launch and verifier-tooling triggers (GPU exact sampler, cooperative launch, ROCm upgrade, AMDGCN checkers, VNNI follow-up): None now; Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain. | Each row is conditional on a measurement in P19 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today. |
| M15 | Experiential-memory credit assignment (NoteTaker advantage replay, Notes to Self): None now; Reopen when memory-program starts a MemRL credit-assignment design over episodic logs (then replay NoteTaker's suffix-return advantage offline on existing logs). | NoteTaker's gains need a trained per-benchmark notebook model; only the advantage logic is reusable, and no memory consumer currently assigns credit across tasks. |
| M16 | Qwen4 PLE host prefetch and Fujitsu PHOTON watch: None now; Reopen PLE host prefetch only if the all-HBM PLE ablation in QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 shows the PLE table must stay on the host; reopen PHOTON when the December release or a paper is fetchable. | Qwen4 Q8_0 peaks at 37.09 GiB on the MI210, so all-HBM PLE is the first fix; the PHOTON press release is unreachable (HTTP 429) and only a July critique is verified. |
| M17 | Code-judge selection probe (filter before judging): None now; Reopen when an EV lane or AutoPilot selection adopts an LLM judge over candidate pools (then run the public-filter vs judge headroom probe on an existing best-of-N pool). | The verified gain holds only on public-pass subsets and the paper's own prospective joint test failed; no current EPYC selection path uses an LLM judge over unfiltered pools. |
| M18 | Constellation closed-form audio bridge probe: None now; Reopen when the multimodal-pipeline track schedules an audio-understanding probe for a text-only local model (then the CPU ridge R@5 probe with 3 seeds and a shuffled control). | The verified result is 100-way latent retrieval with n=100 and one seed, not generation; INF-79 Phase 0 has not started build work. |
| K1 | use upstream exllamav3 v1.5.0 or later if an EXL3 quantization is ever run (the off-by-one is fixed there) and do not apply the fast-quant fork; scalar-only search control loses most of the gain in the paper's own ablation; SOAR is a data-free control arm only; H-Scale's diagonal weighting is the same statistic as the imatrix. | No execution; documentation at Stage 4 through entry dispositions only. |
| K2 | guarded fast path with fallback to the incumbent is a planner seed pattern; a score above the analytical bound is reviewed as an anchor defect, which the existing bound audit already does. | No execution; documentation at Stage 4 through entry dispositions only. |
| K3 | the lane already runs decode inside HIP graphs and Wave 31 covers fused hyper-connections; Perence's remaining claims need hardware features gfx90a lacks or are sizing notes for a later profile. | No execution; documentation at Stage 4 through entry dispositions only. |
| K4 | a per-file, per-device known-answer smoke is the pattern the bring-up box already follows; carry commit 04b24aa5 at the next upstream sync; lane MTP depth-2 acceptance (71.63%) sits inside the range an independent blog reports. | No execution; documentation at Stage 4 through entry dispositions only. |
| K5 | report conversation, structured and prose fixtures separately with acceptance per fixture when Qwen4 serving is benchmarked. | No execution; documentation at Stage 4 through entry dispositions only. |
| K6 | KV2 evicts by masking and never shrinks the cache, so its budgets are not bytes saved. | No execution; documentation at Stage 4 through entry dispositions only. |
| K7 | Harness/RL knowledge records (adapter cost anchors, trainer decision, drift logging, bottleneck diagnostics, RL determinism cost): None; knowledge-only record at the owner. | Recorded as the verified basis for the note-12 answer; the operational work is carried by P15. |
| K8 | Kernel/numerics knowledge records (PDL answer, MFMA rounding classes, MIOpen flags, i8 legs, A5 dot, ea7512b, IQ2 LDS cost): None; knowledge-only record at the owner. | Settled answers or no-port findings; they inform P16/P18/P19 and need no separate work. |
| K9 | Model/architecture knowledge records (no IQ2-resident correction for A3B/DS41, Raven, Hybrid-Recast, PHOTON metric caveat, HAM, NoteTaker cost, all-HBM PLE already boxed): None; knowledge-only record at the owner. | Architecture or capacity facts with no immediate EPYC consumer; D5-W1G-05 is already covered by the open QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 all-HBM PLE ablation. |

### Dec 5 monitor triggers (one dated prose line per monitor at its owner)

- **M11** at `handoffs/active/harness-program.md`: Reopen when harness-hub publishes Qwen4 adapter checkpoints with evals (then extend the merge-eval path), or when HARNESS-ADAPTER-LOCAL-PILOT-1 passes its go rule (then build the file-based adapter-sync shim or an Atropos-style loop), or when a full-weight RL run is proposed.
- **M12** at `handoffs/active/cpu-decode-roofline-program.md`: Reopen only if MOE-TOPR-CORRECTION-KLD-PROBE-1 reaches its stop-on-answer (r=3 KLD <= 0.4x r=0).
- **M13** at `handoffs/active/long-context-program.md`: Reopen when EA-POOL-SCREEN files a 'scoring' verdict (then one learned or head-ablation prior arm), or when goombalab/ark publishes kernel code (then read the decode kernels once).
- **M14** at `handoffs/active/kernel-champion-and-promotion.md`: Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.
- **M15** at `handoffs/active/memory-program.md`: Reopen when memory-program starts a MemRL credit-assignment design over episodic logs (then replay NoteTaker's suffix-return advantage offline on existing logs).
- **M16** at `handoffs/active/model-evaluation-queue.md`: Reopen PLE host prefetch only if the all-HBM PLE ablation in QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 shows the PLE table must stay on the host; reopen PHOTON when the December release or a paper is fetchable.
- **M17** at `handoffs/active/eval-tower-program.md`: Reopen when an EV lane or AutoPilot selection adopts an LLM judge over candidate pools (then run the public-filter vs judge headroom probe on an existing best-of-N pool).
- **M18** at `handoffs/active/speech-and-multimodal.md`: Reopen when the multimodal-pipeline track schedules an audio-understanding probe for a text-only local model (then the CPU ridge R@5 probe with 3 seeds and a shuffled control).

Two refinements from the cross-reference: the learned-prior arm in M13 is supplied by P13 (`KVC-GDN-SCORER-REPLAY-1`), and M16's host-prefetch trigger is the same event as M9's.

## Stage 4 on approval (one filing)

1. **Fix the mark writer first** (correction 2): in `write_anchor_marks`, delete the more-indented child lines of a block-style mark; add the regression test in `test_anchor_gates.py`; memoise `machine_anchor._extract_text`. Run the test, then a full write-marks run on a copy of the index. Then add `INTAKE-ANCHOR-MARK-ORPHAN-FIX-1` and tick it with the test result as evidence.
2. **Write the 43 boxes** with `handoff_box.py add --brief --brief-author intake`, bottom of each track's backlog. Every brief must compile.
3. **Entry updates** on 115 entries as targeted text edits: `integration_disposition`, `disposition_evidence`, `handoffs_updated`. Record decision D1 as a `claim_corrections` row on intake-3573 claim 2 (narrowed to: the CDNA2 test compares raw bits and raises on the first mismatch).
4. **Session file:** append the 21 Dec 5 steering rows after the 25 Dec 6 rows (seq 26 to 46, original seq kept in the reason), persist `stage3_filing`, and keep the Dec 5 session and its archive of Dec 4 intact under `open_prior_sessions` until the filing validates. The Dec 5 session's uncommitted local edit is ignored.
5. **Monitor prose lines** at their owners, digests for intake-3513 to 3627, and re-encounter notes.
6. **Validate and push:** `validate_intake.sh` with and without the plan, handoff index checks, box lint; commit named paths on the lane branch and push. No pull request unless you ask. The transport branch `handoff/dec5-stage3-plan` is left unmerged.

**Limit:** the fork repositories are not in this container, so `brief.py compile` can check `epyc-root` paths only. Briefs that point into `epyc-llama`, `epyc-inference-research` or `epyc-orchestrator` (most of them) have to be compiled on the host. If you prefer, Stage 4 can run on the host from this plan.

## Open points for the operator

1. **Owner for P1 and P2.** They are in `kernel-champion-and-promotion.md` because `rocm-kernel-authoring.md` is completed and `amd-upstream-contribution.md` has no backlog section.
2. **P10 size.** Eight AutoKernel boxes, plus two from Dec 5 in the same track. If you want fewer, I would keep the acceptance file, the mutation-kill table and the Dec 5 numeric-class box.
3. **P14.** One to three days of fork work for a result that can only say "general ability holds". I would decline it unless the memory lane wants the overlay loader anyway.
4. **Class tags** on the three Dec 5 boxes named in the audit.
5. **Where Stage 4 runs:** here (with host-side brief compilation afterwards) or on the host.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| D6-3574-00 | intake-3574 dive d01 | Per-type MMVQ-vs-MMQ crossover sweep on gfx90a for the types upstream leaves on MMVQ up to ne11=8 (Q8_0, Q4_0/Q4_1 if shipped, IQ4_XS), plus Q4_K as a control, on a clean upstream build at or after fda623a with a temporary forced-route knob. | P1 / HIP-MMVQ-MMQ-GFX90A-CROSSOVER-1 |
| D6-3575-00 | intake-3575 dive d02 | Measure, on the MI210 with the served q8_0 K / q4_0 V config, the KV byte share and the attention time share of per-token decode and of MTP verify at d64k and d128k (np 1 and np 4) for Qwen3.8-27B and Qwen4-35B-A3B. Take the KV bytes from config arithmetic (attention layers x KV heads x 416 B per token per KV head). Take attention time from rocprof per-kernel time for the FA kernels against total step time. | P4 / KV-ATTN-SHARE-RECEIPT-1 |
| D6-3575-01 | intake-3575 dive d02 | Run the Octave PyTorch reference quantizer (vllm/v1/attention/ops/rocm_octave.py @ 678cc6e, Apache-2.0) offline on real K/V dumps from Qwen3.8-27B full-attention layers at 32k-128k. Compare attention-output relative error and next-token KLD (teacher-forced, a few long documents) of octave_k3v3_compact / k3v3 / k3v4 against the production q8_0 K + q4_0 V (Mean KLD 0.001482 recorded at d128k) and q4_0+Hadamard. | P4 / KV-OCTAVE-OFFLINE-QUALITY-1 |
| D6-3575-02 | intake-3575 dive d02 | Port Octave to gfx90a in three changes. (a) Replace each __builtin_amdgcn_mfma_i32_16x16x32_i8 (64-bit operands) with two v_mfma_i32_16x16x16i8 on the 32-bit halves, accumulating into the same C (the code states the k-map is free if K and Q share it). Alternatively use one fp16 16x16x16 MFMA with K bytes as 1152-biased fp16 and debias by the sum of q. (b) Replace the decode's fp16-denormal V widening with the... | M1 |
| D6-3575-03 | intake-3575 dive d02 | Record in the FTZ knowledge base that a codebook-to-fp16-denormal widening (Octave MI300 decode) is invalid on gfx90a fp16/bf16 MFMA: inputs below 2^-14 flush to +0. The safe equivalent is the 1024+b normal-range widening. Add that P values in fp16 below 2^-14 also flush, so any bias-correction sum must be FTZ-consistent. | P10 / AKX-FTZ-DENORMAL-RULE-1 |
| D6-3575-04 | intake-3575 dive d02 | Zen 5 CPU Octave KV decode: vpermb codebook lookup (64 codes per instruction), 3-bit plane unpack by shift/and, vpdpbusd on 128-biased codebook bytes times signed int8 rotated query with a 128*sum(q) debias, and FWHT of q in AVX-512. | M1 |
| D6-3576-00 | intake-3576 dive d03 | Download the 4.65 bpw pack (23.4 GB trunk, skip the 41 GB n-gram sidecar) and use its real mixed-K trellis tensors as an EXL3-3a/EXL3-5 fixture: enumerate per-tensor K, record the K histogram by tensor family (shared expert, routed experts, GDN, QSA, MTP). | P5 / EXL3-SAGE-KHIST-FIXTURE-1 |
| D6-3576-01 | intake-3576 dive d03 | Do not adopt 0.0290 as a gate. Re-measure only if a same-corpus BF16 reference exists: run the pack in the author's CUDA stack is impossible here, so instead compute KLD of our own EXL3 CPU/MI210 decode of this pack against the lane's BF16 base logits on the REFTRACES split. | M2 |
| D6-3577-00 | intake-3577 dive d03 | Fold the 3.27 bpw pack into the same safetensors-header K-histogram probe as the 4.65 pack and diff the two allocations per tensor family. | P5 / EXL3-SAGE-KHIST-FIXTURE-1 |
| D6-3578-00 | intake-3578 dive d03 | Reuse the recipe's bench protocol (3 fixed prompts x 4 repeats, 300 tokens, client-side rate from first to last token) as a template when benchmarking Qwen4 DFlash2 on MI210; it is directly comparable only to the author's rows if the prompts are copied from bench.py. | M3 |
| D6-3578-01 | intake-3578 dive d03 | Check whether the 40.96 GB BF16 n-gram table per-token gather cost matters on our host (RAM-resident, 1.13 TB) vs the Dec 4 GGUF PLE (14.1-21.8 GB quantized) path. | M2 |
| D6-3579-00 | intake-3579 dive d04 | If a Qwen4 EXL3 recalibration/quantization is ever run, use upstream exllamav3 >= v1.5.0 (HEAD 1a572759) and do NOT apply exl3-fast-quant; record that the argmin off-by-1 is absent in v1.6.7 and HEAD. | K1 |
| D6-3579-01 | intake-3579 dive d04 | Scope the wave64 HIP quantizer port (already priced 2-4 agent-days in NARIQ-EXL3-FEAS-1) using upstream quantize_tiles_optimized.cuh as the base, and list the exl3-fast-quant ideas as optional stage-2 deltas: 2/4-bit traceback for K=2..4 and warm-started g_scale. | M2 |
| D6-3579-02 | intake-3579 dive d04 | Check whether the unfixed global torch.manual_seed pattern in upstream quantize_exl3_batch is a real multi-GPU nondeterminism (two-GPU run twice, compare svh/suh). | decline: the global-seed pattern only matters when one quantization job spans several GPUs; the lane has one MI210 and runs no EXL3 quantizer, so there is nothing to compare |
| D6-3580-00 | intake-3580 dive d05 | Host byte-exactness probe: for Q8_0 weights of the Q38FN/frontdoor shapes, run the fork's mul_mat (iqk Q8_0 zmm on/off, vec_dot path) at ne11 in {1,2,5,8,16,31,32,64} and nth in {1,24,48,96}, byte-compare each (row, token) output across configurations; additionally diff the iqk Q8_0 zmm kernel's int->float and accumulation order against ggml's vec_dot (block-order 8-lane FMA) to record where the association differs. | P7 / CPU-Q8-BATCH-THREAD-BYTE-EXACT-1 |
| D6-3580-01 | intake-3580 dive d05 | Do not port q8r_vnni_range or the A5 order to the fork; keep as a reference. Optionally compile llm.asm on a Zen 5 host and run its prefill at -t 1/8/16 to verify the relayed byte-identity and tok/s on the 9655. | M9 |
| D6-3581-00 | intake-3581 dive d06 | Probe lone-straggler promotion: in the MI210 np=4 and np=8 bursts, log per-step graph reuse and rebuilds as the active slot count falls to 1, and test promoting the last slot to the np1 graph (reuse the np1-captured graph, not a multi-bucket pool). | P2 / HIP-GRAPH-REUSE-TAIL-PROBE-1 |
| D6-3581-01 | intake-3581 dive d06 | Drafter precision A/B measured cold: run the DFlash2/MTP drafter at Q8_0 vs Q4 on gfx90a with the target verify executed immediately before the drafter step, timing the drafter block in us and end-to-end t/s, with drafter weights size vs 8 MB L2 recorded. | M3 |
| D6-3581-02 | intake-3581 dive d06 | Size the GDN recurrent state for the served Qwen4/Qwen3.6 hybrid models per slot (layers x heads x dk x dv x bytes) and compare with MI210 8 MB L2 and with per-token weight sweep. | K3 |
| D6-3581-03 | intake-3581 dive d06 | CPU lane: hugepage warm-up of a read-only n-gram/PLE table (mmap + MADV_HUGEPAGE + background first-touch, NUMA-local under NPS4). | M9 |
| D6-3581-04 | intake-3581 dive d06 | Compare Perence fused HC and parallel-router claims against lane W31C and W31E; no new work. | K3 |
| D6-3582-00 | intake-3582 dive d06 | No separate action; the hugepage warm-up item is folded into the intake-3581 monitor actionable. | M9 |
| D6-3583-00 | intake-3583 dive d07 | Add context-row extension to the lane's draft_vocab_32k sub-head: at each request add the prompt's most recent ~768 tokens and the anchor token to the scored rows (Basalt's DFlash2 head does this; tqLLM subset head alone does not) and re-run the d1k/d32k ABBA that failed at d32k (acc -4.18 pp). | P8 / MTP-DRAFTVOCAB-CTXROWS-AB-1 |
| D6-3583-01 | intake-3583 dive d07 | Add copy-draft-over-MTP-first-draft substitution and record the share of steps using it as an acceptance-by-context diagnostic when measuring MTP at d1k/d8k/d32k, to separate genuine MTP acceptance from copy hits. | M3 |
| D6-3583-02 | intake-3583 dive d07 | Adopt the gate pattern: a per-(model file, device) known-answer smoke (five answers incl. an 8.6K needle plus a 4-concurrent check, garbage heuristic) run on MI210 and on CPU before a model_registry.yaml row is marked supported. | K4 |
| D6-3583-03 | intake-3583 dive d07 | Port the tensor-core QSA prefill kernel to MFMA. | decline: the repository documents no prefill kernel design to port and its speed figure is a release-card number not found in the repository; the lane already has its own matrix-core attention prefill as the comparison point |
| D6-3584-00 | intake-3584 dive d07 | When the lane benchmarks MI210 Qwen4 (Q38FN) serving, report the three-fixture split (conversation/structured/prose) with acceptance and draft length per fixture, as Basalt's community preset does, rather than one blended tok/s. | K5 |
| D6-3584-01 | intake-3584 dive d07 | Evaluate the hottest-first routing-profile pre-placement plus periodic swap rounds against the lane's ClassLRU/RankServe replays (offline, on retained MCT1 traces): add Basalt's decay 0.85 swap-round policy as a comparison arm. | M8 |
| D6-3584-02 | intake-3584 dive d07 | Run Basalt's row-invariance idea as a test: batch_identity-style check (each slot's tokens alone vs together, greedy) on the lane's multi-slot MI210 server with experts split CPU/GPU. | M1 |
| D6-3584-03 | intake-3584 dive d07 | Port the engine or its NVFP4 kernels. | decline: the engine is built on 4-bit floating-point tensor hardware that the MI210 does not have; the ideas that do transfer (context rows, fixture split, swap policy, row invariance) are kept in their own rows |
| D6-3585-00 | intake-3585 dive d08 | Add a per-kernel-task acceptance file (pre-declared, hash-pinned before the planner runs): equivalence tier EXACT (bitwise on a named case-set hash) or NUMERIC (KLD/NMSE thresholds), permitted change (work split/traversal only vs reduction-order change), output write extents, allowed dispatched kernels/library calls, and the significance rule; the keep gate refuses if the file hash at keep differs from the hash... | P10 / AKX-TASK-ACCEPTANCE-FILE-1 |
| D6-3585-01 | intake-3585 dive d08 | Byte-pin the timed artifact: record sha256 of the HIP code object / libggml-hip / CPU shared object in both the correctness leg and the timing leg of a keep, and refuse a keep when they differ or when the digest is missing. | P10 / AKX-ARTIFACT-BYTE-PIN-1 |
| D6-3585-02 | intake-3585 dive d08 | Record the guarded-fast-path-with-fallback pattern in the planner seeds: specialize on a runtime precondition (alignment, shape class, table validity, aliasing) and jump to the incumbent path when it fails, so the incumbent stays the semantic reference. | K2 |
| D6-3585-03 | intake-3585 dive d08 | Do not pursue Lean/Arm64 proof tooling for HIP or AVX-512; monitor for an x86 release by Tacit or a CDNA semantics in Lean. | decline: the Lean machine model covers Arm64 integer code only, with no x86 or CDNA semantics, and floating point, vector instructions and threads are outside what it proves; equivalence is enforced here by bit-identity and KLD gates |
| D6-3589-00 | intake-3589 dive d09 | Add a local per-tensor twin signal to GGUF-RECIPE-SEARCH: with a frozen reference (BF16 or Q8_0 per the REFTRACES manifest) and the candidate file, dump per-layer hidden-state or per-tensor layer-output error on the search-split tokens and rank candidates by it before full KLD. | P6 / GGUF-RECIPE-LAYER-PROXY-1 |
| D6-3589-01 | intake-3589 dive d09 | Record the black-box-vs-targeted-control result as knowledge: scalar-PPL-only controls forfeited most of the gain in the paper's n=4 test. | K1 |
| D6-3590-00 | intake-3590 dive d09 | CPU prototype of a CHALICE-style Hessian-aware re-quantizer for one Q4_K tensor (then IQ4_XS): collect full H=XX^T from the reference on calibration tokens for one layer input, start from the llama.cpp imatrix-quantized Q4_K codes, run exact-verifier coordinate/scale moves on d (fp16), dmin, sc/m (0..63) and 4-bit codes, repack to legal Q4_K bytes, verify round-trip through ggml dequantize and compare F and... | P6 / Q4K-HESSIAN-SCALE-REFIT-PROBE-1 |
| D6-3590-01 | intake-3590 dive d09 | Track SOAR/ScaleSweep/SoScale/OSFP4 (the other FP4 scale-search papers CHALICE builds on) for a Hessian-aware scale step that is simpler than CHALICE's full sweep. | M2 |
| D6-3591-00 | intake-3591 dive d08 | Add timing with rotated input addresses and base-pointer alignments to op-level perf mode (the screen before serving A/B): allocate a pool of input copies larger than L2/L3 (MI210 L2 8 MB; Zen 5 32 MB L3 per CCD) and cycle copies per iteration; report paired median with and without rotation. | P10 / AKX-ADDR-ROTATION-TIMING-1 |
| D6-3591-01 | intake-3591 dive d08 | Banned-call and dispatch allowlist scan per kernel task: record dispatched kernel symbols (GPU: roctracer/rocprof kernel names; CPU: nm -u and call-target diff) during the correctness and timed legs and fail if a candidate adds library GEMM/attention routes (rocBLAS, hipBLASLt, AITER, MIOpen), host copies or synchronizations in the timed region, or reuses the incumbent kernel, unless the task's acceptance file... | P10 / AKX-DISPATCH-ALLOWLIST-SCAN-1 |
| D6-3591-02 | intake-3591 dive d08 | Add hidden gate cases: a seeded shape/dtype/alignment generator whose seed and outputs are held by the evaluator (analogue of 20 public + 80 hidden), larger than the visible canary set, with a degeneracy check (distinct shapes, non-constant outputs, nonzero read set) before use; a keep needs the hidden set to pass. | P10 / AKX-HIDDEN-CASES-1 |
| D6-3591-03 | intake-3591 dive d08 | Scoring: keep S as is (identical to the CANN difference form; descriptive_only); add a compute term to Tsol for compute-bound MFMA/AVX-512 ops (max over bytes/BW and flops/peak, as the six-unit max in T_HW) before using S on prefill GEMMs; keep the tripwire's hold-not-reject on beyond-limit results (cap and attribution review analogue). | M4 |
| D6-3591-04 | intake-3591 dive d08 | Content-address the task/case manifest: SHA-256 of each case table and generator revision in the acceptance file so results are comparable only within a revision. | P10 / AKX-TASK-ACCEPTANCE-FILE-1 |
| D6-3592-00 | intake-3592 dive d10 | Host check then paired A/B of the hnorm fix on the Qwen4-35B-A3B MTP path: git merge-base --is-ancestor 0a069810 HEAD; if absent cherry-pick the 2-hunk diff onto the fork's qwen4exp.cpp (fork graph_mtp near qwen4exp.cpp:596 per speculative-decoding.md:L30) and run old vs new on MI210 (Q8_0, np=1) and Zen 5 48T (Q8_0, same as Chain #86), reporting acceptance per draft position (pos1/pos2/pos3) plus 0 token diffs... | P9 / QWEN4-MTP-HNORM-AB-1 |
| D6-3592-01 | intake-3592 dive d10 | Record nextn.hnorm shape (gguf-dump) for every Qwen4/Q38FN MTP GGUF in the registry before the cherry-pick, and keep an old-binary fallback. | P9 / QWEN4-MTP-HNORM-AB-1 |
| D6-3592-02 | intake-3592 dive d10 | Separate A/B on Q38FN (Qwen3.8-Flash-Next + MTP, qwen4exp graph) because its MTP training convention is unknown here. | P9 / QWEN4-MTP-HNORM-AB-1 |
| D6-3593-00 | intake-3593 dive d10 | Measure lm_head share of one MTP draft step (rocprofv3 on MI210, perf/ggml graph timing on Zen 5) for the Qwen3.6-35B-A3B-MTP-Q8_0 and Qwen4-35B-A3B-Q8_0 draft graphs, with the fork's existing LLAMA_MTP_DRAFT_VOCAB sub-head as the stand-in for a trimmed head. | P8 / MTP-LMHEAD-SHARE-1 |
| D6-3593-01 | intake-3593 dive d10 | Find or train a Qwen3.5/3.6 MTP checkpoint with a trimmed head plus a producer for the d2t GGUF; monitor upstream for a Qwen MTP converter that writes d2t. | M3 |
| D6-3593-02 | intake-3593 dive d10 | When the fork next syncs upstream, carry 04b24aa along with any qwen35/qwen35moe MTP changes and confirm no regression for combined GGUFs (d2t absent path). | K4 |
| D6-3594-00 | intake-3594 dive d11 | Adopt the test-time-compute adoption receipt: Eval-rigor rule: any test-time-compute (loop/depth/thinking) adoption claim must carry (a) paired per-item outcomes on n>=400 items with exact McNemar p<0.05 and CI lower bound >0, (b) a same-config rerun arm or d=1/identity control reported alongside (observed stock-vs-stock spread must be smaller than the claimed gain), (c) length-truncation-stratified result... | P11 / EV-TTC-ADOPTION-RECEIPT-1 |
| D6-3596-00 | intake-3596 dive d11 | Eval-rigor rule/receipt for test-time-compute claims: Eval-rigor rule: any test-time-compute (loop/depth/thinking) adoption claim must carry (a) paired per-item outcomes on n>=400 items with exact McNemar p<0.05 and CI lower bound >0, (b) a same-config rerun arm or d=1/identity control reported alongside (observed stock-vs-stock spread must be smaller than the claimed gain), (c) length-truncation-stratified... | P11 / EV-TTC-ADOPTION-RECEIPT-1 |
| D6-3597-00 | intake-3597 dive d11 | Port-evidence threshold for a llama.cpp loop path on qwen4exp: fund the port (est. 3-5 eng-days per LOOPED-FLASH note: virtual layers for core L12..27 with (T-1)*12 GDN + (T-1)*4 QSA state slots, HC entry blender, 4 mixers, per-pass state in spec-decode rollback) only if a paired offline re-score of a published trace set shows n>=400, exact McNemar p<0.05, gain >=2 pp on both-stopped items, AND wall-clock per... | M3 |
| D6-3598-00 | intake-3598 dive d12 | GGUF-side reversible overlay loader for the Mubit patch: at load, read the patch (6,144 global row ids + BF16 deltas), keep them in a side table keyed by global PLE row, add delta to the dequantized gathered row in F32 at lookup time (no requantization of the 20.48B-param table), and swap in dequant+delta+requant copies of the four layer 36-39 tail tensors (1.05M params each) from a kept original. Row width 128... | P14 / MEM-QWEN4-PLE-OVERLAY-PROBE-1 |
| D6-3598-01 | intake-3598 dive d12 | Ask Mubit for the 512-fact set, prompts, rephrases, baseline definition and the table-only (92%) patch; read EngramEdit (arXiv 2610.10533) as the independent method comparison. | M6 |
| D6-3599-00 | intake-3599 dive d12 | Run our own paired harness x sampler A/B on the Qwen4 slot rather than inheriting board ranks; fold the board's 0.2-vs-1.0 hang metric (call past 600 s or 30k tokens) into the receipt. | P12 / HARNESS-QWEN4-SAMPLER-AB-1 |
| D6-3599-01 | intake-3599 dive d12 | Watch results/index.json releases for Qwen4 re-runs and per-harness sampler disclosures. | M5 |
| D6-3600-00 | intake-3600 dive d12 | Sampler A/B on the Qwen4 slot: 3 temperatures x 2 min_p arms on our own harness tasks. | P12 / HARNESS-QWEN4-SAMPLER-AB-1 |
| D6-3601-00 | intake-3601 dive d13 | Offline replay of KV2 scorer (KeyDiff proxy -> probe reconstruction -> max attention) on one long agent prefix at 2/5/10% budgets against the deployed Expected-Attention compaction, with a task-accuracy check, using the existing 60-item AM-PORT-2B-style harness. | M10 |
| D6-3602-00 | intake-3602 dive d13 | Build a load-dependent speculation on/off policy table at np=1/4/8 for the Qwen4 MI210 lane and the Zen 5 lane, using existing measurements (Wave 31 non-spec step times: np=1@128k 9.23 ms ITL, np=4@32k 19.75 ms ITL, np=8@32k 29.85 ms ITL, progress/2026-12/2026-12-05-s1.md:L71-L79 @ 5d731fe; DFlash2 np=4 results SPEC-CONF-2 and SPEC-COPY-PROBE-1, speculative-decoding.md:L100-L101 and L124 @ 5d731fe) to locate B*. | P3 / SPEC-NP-ONOFF-CURVE-1 |
| D6-3602-01 | intake-3602 dive d13 | Design (not build) a HIP graph cache keyed by (active slot count x spec mode) so a mode or slot-count flip hits a pre-captured graph instead of a rebuild. | P2 / HIP-GRAPH-SLOTMODE-KEY-DESIGN-1 |
| D6-3602-02 | intake-3602 dive d13 | Evaluate remaining-step-aware queue ordering for the orchestrator's multi-slot agent traffic as a monitor item. | M7 |
| D6-3603-00 | intake-3603 dive d14 | Measure draft-KV byte share and draft-prefill/draft-step time share for Qwen3.8-27B + DFlash2 at np=4/8 x 32k/64k on MI210 (read cache sizes from llama-server load log; draft-step share from existing round trace). | P4 / KV-ATTN-SHARE-RECEIPT-1 |
| D6-3603-01 | intake-3603 dive d14 | Adopt only the acceptance-aligned RL recipe as an optional stage for the existing dflash2_ft trainer (path-level reward over accepted prefix) if a DFlash2 retrain is ever funded | M3 |
| D6-3604-00 | intake-3604 dive d14 | Run the released Spancast weights (zero-shot) against a Qwen3.8/Qwen4 target on our own agent-code prompts truncated to <=2k tokens, comparing tau to DFlash2/MTP and to our n-gram/suffix path, on a GPU host. | M3 |
| D6-3604-01 | intake-3604 dive d14 | Do not port or fund long-context retraining (training code unreleased; 11.2 H100-GPU-h at 2k is the known cost, unknown at 32k+). | decline: training code is unreleased and the published drafter loses its lead beyond 2k-token contexts, while lane agent prompts run to 32k and more |
| D6-3605-00 | intake-3605 dive w2a | Offline CPU quality probe: run reference_quantize/reference_dequantize (torch CPU) on real Qwen3.8-27B K/V dumps (head 256, rope 64) for k3v4/k3v3/compact, compare per-layer attention-output error and attention-output KLD with q8_0 K / q4_0 V and q4_0+Hadamard | P4 / KV-OCTAVE-OFFLINE-QUALITY-1 |
| D6-3605-01 | intake-3605 dive w2a | Measure KV byte share and attention-kernel time share of decode at d64k/d128k (np 1 and 4, decode and MTP verify) on Qwen3.8-27B under q8_0 K / q4_0 V | P4 / KV-ATTN-SHARE-RECEIPT-1 |
| D6-3605-02 | intake-3605 dive w2a | gfx90a port of the Octave kernels (see dive port plan): arch plumbing, i8 MFMA 16x16x16 pairs, normal-range V widening, flush-aware debias, portable-decode enable for a first correctness tier | M1 |
| D6-3605-03 | intake-3605 dive w2a | Record the CDNA2 rule: fp16 denormal V widening and sub-2^-14 P are flushed by MFMA; the debias sum must use the post-flush value | K3 |
| D6-3606-00 | intake-3606 dive w2b | Do not probe SOAR directly; use as the data-free control arm if the scale-refit probe in the SoScale entry is run (a weight-MSE refit of Q4_K d/dmin/sub-scales vs the imatrix-weighted one). | K1 |
| D6-3607-00 | intake-3607 dive w2b | Scale-only, exact-error-verified re-fit of Q4_K sub-block scales (and d/dmin) on one tensor using the full Hessian block per 32-wide sub-block, codes re-rounded, versus the stock imatrix quantizer; then arm B adds GPTQ-style column compensation. | P6 / Q4K-HESSIAN-SCALE-REFIT-PROBE-1 |
| D6-3608-00 | intake-3608 dive w2c | Specify hidden gate cases as seeded generator output with the seed held by the evaluator outside the planner's reachable paths; require the same coverage spec as visible cases (>=50% non-tile-aligned, prime-biased extents, uniqueness of numel/attrs/value-range, inf/NaN/zero ranges), 4x the visible count, plus a degeneracy check. | P10 / AKX-HIDDEN-CASES-1 |
| D6-3608-01 | intake-3608 dive w2c | Add a score-above-bound review rule already matched by BOUND-AUDIT; no new work. | K2 |
| D6-3609-00 | intake-3609 dive w2c | Write the per-task acceptance file with a pre-declared 'allowed difference' (EXACT bits vs KLD/NMSE tier, write extents, permitted reduction-order change) and a fresh-copy replay: re-apply the candidate onto a pristine anchor tree with reference files byte-checked, then run the gate. | P10 / AKX-TASK-ACCEPTANCE-FILE-1 |
| D6-3609-01 | intake-3609 dive w2c | Do not pursue Lean/proof tooling for HIP/AVX-512 numeric kernels on the strength of this paper. | decline: the proved fragment excludes floating point, vector instructions, threads and input-output, which is all of a numeric GPU or CPU kernel |
| D6-3610-00 | intake-3610 dive w2b | Only as a second-stage idea: after GGUF-RECIPE-SEARCH has 20+ scored candidates, offline-test 3-5 hand-written or LLM-written per-tensor proxies (e.g. weight-norm x activation-entropy x depth decay, imatrix-weighted weight error) for Spearman >= 0.8 against the scorer KLD; discover nothing new until that baseline exists. | M2 |
| D6-3611-00 | intake-3611 dive w2e | Carry the post's sampler (temp 1.0, top-p 0.95, top-k 20, min-p 0.0) and the non-thinking-sampler caveat into the Qwen4 slot eval request template, and add a bare reasoning_effort:'off' probe to confirm or refute the Jinja HTTP 500 on the lane's Qwen4-35B-A3B.jinja | P12 / HARNESS-QWEN4-SAMPLER-AB-1 |
| D6-3611-01 | intake-3611 dive w2e | Compare lane MTP acceptance per depth (d2 71.63%, AL 2.440) to the post's 59-78.5% at n-max 2 as a plausibility cross-check only | K4 |
| D6-3611-02 | intake-3611 dive w2e | Do not adopt Strata or other custom engines on this evidence; the post shows stock llama.cpp beating Strata on prefill and cache reuse for this model | decline: the post measures stock llama.cpp ahead of the custom engine on prefill and cache reuse for this model, so there is no evidence to adopt another engine |
| D6-3612-00 | intake-3612 dive w2d | Dense-model scorer replay on MI210: run KVSquaredPress vs kvpress ExpectedAttentionPress on one saved long agent prefix on a dense Qwen3-8B (torch-ROCm HF, eager disabled) at compression_ratio 0.98/0.95/0.90 with a 20-question accuracy check. | M10 |
| D6-3612-01 | intake-3612 dive w2d | Record the masking-only caveat on any bytes-saved arithmetic that cites KV2. | K6 |
| D6-3613-00 | intake-3613 dive w2d | Measure B* on MI210 as a curve: spec on vs spec off at np = 1, 2, 4, 6, 8 on Qwen3.8-27B with the production drafter, the same N requests per np, and report throughput ratio per np (the JS2 toggle_speed-test.sh output format: per-run avg/p50/p90/p95 JCT, throughput). | P3 / SPEC-NP-ONOFF-CURVE-1 |
| D6-3613-01 | intake-3613 dive w2d | Design the HIP-graph reuse key as (padded slot count bucket x spec mode x qlen), with power-of-two slot-count buckets capped (SGLang uses <=128 pow2 buckets, vLLM uses explicit capture sizes); enumerate at most ~8 buckets x 2 modes and measure per-graph memory on MI210. | P2 / HIP-GRAPH-SLOTMODE-KEY-DESIGN-1 |
| D6-3613-02 | intake-3613 dive w2d | Do not port the remaining-step SRTF scheduler or the 5 s metrics loop. | decline: the remaining-step scheduler and its metrics loop target queues of 64 or more concurrent jobs; the lane serves at most 8 slots, where the paper itself shows decode latency and not queueing dominates |
| D6-3614-00 | intake-3614 dive w2d | GS-27B-SCORE: offline scorer replay on the hybrid 27B. Capture beta, g, //v// for the 48 GDN layers during one prefill of an AM-PORT-2B item (HF-transformers bf16 on host CPU or MI210, hooks only), apply the shipped configs/qwen38_27b/mlp_scorers_umax.npz and gate_heads.json in numpy, emit per-layer keep lists at keep 0.8/0.5/0.2, and score the 60-item AM-PORT-2B harness with the keep list injected into... | P13 / KVC-GDN-SCORER-REPLAY-1 |
| D6-3614-01 | intake-3614 dive w2d | Fused extraction cost check: measure what it takes to emit beta, g and //v// from the GGML gated-delta-net path in llama.cpp (read-only graph output vs hooks) and time the 864->64->1 MLP over 262K tokens on Zen 5 (AVX-512) and MI210. | M10 |
| D6-3614-02 | intake-3614 dive w2d | Qwen4-35B-A3B estimator: run the paper's recipe (LOO labelling on ~2.4K 1K-token documents, 10 MLP groups) on the 35B-A3B. | M10 |
| D6-3615-00 | intake-3615 dive w3a | Extend the existing seeded-fault proof of the AK canary suite into a small mutation-kill table: plant about 20 rule-style mutants (precision: drop fp32 accumulate to fp16 / remove softmax max-subtraction; boundary: delete tail guard, ceil->floor grid; sync: remove barrier / __syncthreads->__syncwarp; index: swap stride; semantic: tie-break flip) in one known-good HIP FA or SOFT_MAX kernel and one AVX-512 kernel,... | P10 / AKX-MUTATION-KILL-TABLE-1 |
| D6-3615-01 | intake-3615 dive w3a | When a NUMERIC-tier check is used (NMSE, KLD<=0.003), record per-case output RMS next to atol-equivalent and fail the case as vacuous if an all-zeros or constant output would pass; use same-sign inputs when scaling magnitudes for stress. | P10 / AKX-MUTATION-KILL-TABLE-1 |
| D6-3616-00 | intake-3616 dive w3a | Add a mechanism-validation field to the keep receipt: for each accepted kernel, record the profiler signature the change was supposed to produce (LDS bytes, VGPR count, instruction mix from llvm-objdump on gfx90a; vector-op mix on Zen 5) and refuse a keep whose signature does not move as declared. | M4 |
| D6-3617-00 | intake-3617 dive w3b | GS-REPLAY (single design, see gatingkv actionable): capture beta/g///v// for the 48 GDN layers on 3 saved prefixes (HF bf16 hooks, CPU or MI210), score with the shipped 27B npz via scorer_scores_serial, and compare against EA scores and controls. | P13 / KVC-GDN-SCORER-REPLAY-1 |
| D6-3617-01 | intake-3617 dive w3b | Qwen4-35B-A3B estimator training (10 of 40 layers) only after Stage B is KEEP. | M10 |
| D6-3618-00 | intake-3618 dive w3b | Fold into GS-REPLAY Stage A/B: add (i) a teacher-forced KL of each keep-set against FULL on the reference answers as the cheap screening metric before any 60-item run, and (ii) an arm that gives EA scores the paper's mass-based per-head budgets instead of uniform keep. | P13 / KVC-GDN-SCORER-REPLAY-1 |
| D6-3619-00 | intake-3619 dive w3c | Do not build a diagonal scale-refit arm separate from stock imatrix; instead use H-Scale's Table 7 style window-recovery metric and Sec 3.4 layer-output-error ladder (max-abs, unweighted, diag-weighted, oracle) as the reporting template for the Q4_K scale-refit probe (see nvlocalhessian actionable). | K1 |
| D6-3621-00 | intake-3621 dive w3c | Scale-only, exact-error Q4_K probe on ONE tensor, CPU only: take a stock-imatrix Q4_K tensor (already quantized with the usual tensor-wide imatrix), capture X (about 4096-16384 tokens) for that layer, build the 256x256 per-super-block Hessian H_b = X_b^T X_b (damped by 0.3 x mean diagonal as ModelOpt does), then re-fit only the 8 six-bit sc and 8 six-bit m values plus fp16 d and dmin per super-block (coordinate... | P6 / Q4K-HESSIAN-SCALE-REFIT-PROBE-1 |
| D6-3622-00 | intake-3622 dive w3d | Run the Part 2 OpenCode vs Pi readout on the Qwen4 slot with three added single-property arms: (a) reasoning_content replay on/off through our /v1; (b) OpenCode str_replace (9 fuzzy replacers) vs Pi multi-edit edits[]; (c) OpenCode with its default ~11 tools vs a 4-tool subset (read, bash, edit, write). | P12 / HARNESS-QWEN4-PROPERTY-ARMS-1 |
| D6-3622-01 | intake-3622 dive w3d | Record Qwen4 sampler (T 1.0 top_p 0.95 top_k 20) explicitly in the OpenCode config for the slot and log harness-sent temperature per call. | P12 / HARNESS-QWEN4-SAMPLER-AB-1 |
| D6-3623-00 | intake-3623 dive w3d | Independent ability check for a GGUF PLE-patch overlay: patched vs unpatched Q8_0, same seeds, paired McNemar: our pinned full198 suite (n=198) plus IFEval 541 prompts or a >=200 slice and a code slice (>=100), plus KLD/top-p agreement on the 10,240-token run; add the EngramEdit-style six tasks only as a comparability row with n>=500 per task (their n=100 cannot resolve a 2-point loss). | P14 / MEM-QWEN4-PLE-OVERLAY-PROBE-1 |
| D6-3624-00 | intake-3624 dive w3d | Add the 'gfx90a fp16/bf16 MFMA flushes denormals; never encode data as fp16 denormals; P<2^-14 also flushes' rule to the kernel keep-gate checklist, citing the PyTorch note and the EXL3 proof. | P10 / AKX-FTZ-DENORMAL-RULE-1 |
| D6-3625-00 | intake-3625 dive w4a | Amend W3A-01 (mutation-kill table): when a mutant survives the gate, run a bounded structured-value witness search before counting it as equivalent: the 21 value-policy battery (zeros, near-zero/denormal, extreme magnitude, sign patterns, sparsity, last-element and tail boundary, cancellation rows) x 3 seeds, about 100 cases; report survivors as 'unresolved' (not 'equivalent') and keep them out of the kill-rate... | P10 / AKX-MUTATION-KILL-TABLE-1 |
| D6-3626-00 | intake-3626 dive w4a | Amend the numeric tier from a global NMSE / policy threshold to a per-element derived bound for the semantics-preserving kernels: compute in float64 the case result v and S_i = sum/terms/ (same data with /w/,/a/), accept /o-v/ <= B_i with B_i = (K_blocks+2) u32 S_i (worst-case, no zero-mean assumption; u32=2^-24) + u_out/v_i/, where u_out is the output format's unit roundoff (half-ulp store), plus a deterministic... | P10 / AKX-NUMERIC-TIER-ELEMENT-BOUND-1 |
| D6-3626-01 | intake-3626 dive w4a | One-minute MI210 calibration run: on gfx90a, measure the signed accumulation error of fp16-input MFMA (16x16x16 f16, and the i8 variant for exactness) against float64 on same-sign positive inputs for K=256..16384, test whether the accumulator is biased toward zero (numoracle's truncation test) and fit block period b; and test flush of fp16 subnormal inputs. Decide from it whether the truncation charge... | P10 / AKX-NUMERIC-TIER-ELEMENT-BOUND-1 |
| D6-3627-00 | intake-3627 dive w4a | Amend the independent ability check of the GGUF n-gram/PLE patch overlay (d12 Probe 2 / w3d item 3) to add five measurements it does not yet name: (a) full-answer decode scoring, not first-token rank, with strict EM and boundary-aware hit reported separately; (b) at least two unseen paraphrase forms per fact, scored per arm tail-only / table-only / both; (c) a same-relation unwritten-entity control set (n>=50,... | M6 |
| D5-W1A-01 | intake-3513 | Add optional levers[].chain_timeline (schema amd-ai-lab.chain_timeline.v1: unit 'us', window decode_token/moe_block, shape string, before/after {commit, launches, span_us, kernels[{k,start_us,dur_us}]}, saved_us, n_windows, internal{trace paths + sha256}) and render it in renderLeverRows (app.js:527-555 @ d6f22d3) as a static two-lane SVG row (colspan=6) under the lever. NO prologue_us field and NO launch-gap segment (not observable on MI210). First fix the source drift: data/serving_scoreboard.json has 8 levers / 6 eras vs 28 / 12 in catalog.json, so running export_amd_ai_lab.py today would drop 20 levers. Exporter needs no code change (levers pass through; chain_timeline.internal is stripped by strip_internal). Seed row: 'Wave 5 (Ink2+35g)' cc512e8cd from /mnt/raid0/llm/tmp/c26-campaign-20261130/w5_ink2_trace_{off,on} (reproduces the row's 3,581.8 -> 3,346.2 GPU ms exactly). Done when: node --check app.js, node tests/browser.cjs and one rendered strip whose saved_us equals the trace recomputation. | P16 / AMD-AI-LAB-CHAIN-TIMELINE-1 |
| D5-W1A-02 | intake-3513 | Preserve the raw rocprofv3 before/after kernel_trace.csv pairs behind lever rows: copy (zstd) + sha256 the scratch traces (89 under /mnt/raid0/llm/tmp/s1-q4-fuse/, plus c26-campaign w5_ink2_trace_off/on) into epyc-inference-research data/ or a retained-raw dir, keyed by commit SHA, not wave label (S1 'Wave 23' in C27-r9 and s1-q4-fuse/wave23_* are different levers). Capture the missing OFF trace for Wave 16A (GGML_HIP_Q8MF_TRIPLE_W16A=0, same binary 5eca1729e, Qwen3.6 tg128@d1024) so its row has a pair. | P16 / AMD-AI-LAB-TRACE-RECEIPTS-1 |
| D5-W1A-03 | intake-3513 | Qwen4 MI210 PLE host prefetch: the n-gram row ids are already computed host-side in llm_graph_input_ple::set_input (qwen4exp.cpp:1556-1626 @ 23309c0d1, single PLE layer :72), so gather the ple_n_heads x n_tokens rows from the host table in set_input into a small pinned staging input (or launch the H2D on a second HIP stream at graph start with an event wait at the PLE layer) instead of the mid-graph CPU GET_ROWS split. Gates: GGML_SCHED_DEBUG split count drops by the PLE split; bit-exact logits vs default-PLE; then np=1 d1k/d32k and MTP d2 tg on MI210 vs default-PLE (75.62 / 60.46 t/s) and vs the pending all-HBM PLE ablation. | M16 |
| D5-W1A-04 | intake-3513 | Size the gfx90a substitute for PDL on the Qwen4 hyper-connection chain (combine+norm -> down+SiLU -> up+gate-mix -> router GEMM; in-house k_q4hc_mix / cmix8 / router kernels): (1) microbenchmark a 2-kernel dependent chain vs the fused kernel under HIP-graph replay to get the per-boundary cost in us (the 'saved' the dashboard can quote); (2) in the fused or persistent (atomic generation barrier, Wave 14B-Fix pattern) kernel, issue the next stage's weight loads before the barrier spin. Drop at the first gate if per-boundary cost is < 1 us. | P19 / QWEN4-HC-CHAIN-FUSION-SIZING-1 |
| D5-W1A-05 | intake-3513 | Census: with Qwen4 MTP d3 and sampling temp 1.0 / top-k 20 / top-p 0.95 on MI210, record from one rocprofv3 trace whether verify-step top-k runs as the vocab-split two-pass kernel (k_top_k_fast_p1/p2, ggml-cuda/top-k.cu:235-278 @ 23309c0d1, grid nb x nrows) or as one block per row (k_top_k_radix, :73-144), and whether top-p/backend sampling is on (common/sampling.cpp:414-429 turns backend_sampling off for grammar/reasoning budget/rng_poskey). If one-block-per-row is hit, route verify to the split kernel. | decline: premise overturned — served verify sampling runs on the CPU in llama-server v11, so a GPU top-k census has nothing to count; the CPU sampler timing replaces it |
| D5-W1A-06 | intake-3513 | Cite batch-invariant RL (0/682,536 mismatches, 79.4-92.7% throughput) as the throughput cost of determinism; no RL rollout on this host. | K7 |
| D5-W1A-07 | intake-3520 | Forward-port llama.cpp PR #33702 (merge a105b192467c; reshape the MTP eh_proj input to 2D) as one commit onto the llama.cpp-experimental Qwen4 branch. Gates: test-llama-archs -a qwen4exp (CPU) + test-backend-ops; identical greedy text MTP on/off; then MI210 and CPU 24T pp2048/pp8192 with MTP on vs off (expect the MTP prefill overhead to shrink; decode unchanged). | P19 / QWEN4-MTP-EHPROJ-PR33702-PORT-1 |
| D5-W1B-01 | intake-3515 | MI210 hand-off microbench (K1b/K1e equivalent): (a) llama.cpp HIP per-layer graph-split cost with a tiny per-layer CPU island (-ot norm weights=CPU) on a dense model, np=1, tg128; (b) a single-workgroup HIP spin kernel on hipHostMalloc fine-grained coherent memory vs a BAR-mapped device buffer, 8 KB payload round trip, n=2,000. Output: us per hand-off, p99. Gate: if (b) <= 10 us and (a) >= 100 us, file a design note that the C24 cpu-share collapse floor is scheduler hand-off, not CPU compute. | M12 |
| D5-W1B-02 | intake-3515 | Offline CPU-only gate for Q38FN before any MI210 build: build an IQ2_XXS-routed-expert + served-UD-IQ4_XS-rest hybrid GGUF, measure r=0 KLD vs the UD-IQ4_XS reference (A/A floor alongside), then emulate r=3 top-gate replacement via an eval callback (port of the source's moe-emulate). Proceed only if r=3 KLD is within a predeclared multiple of the A/A floor AND the projected MI210 decode (IQ2 resident, 31.9 GiB) beats the in-house 76.68 t/s moe-cache hybrid. | M12 |
| D5-W1B-03 | intake-3515 | Record: do not pursue IQ2-resident + CPU-corrected experts for Qwen3.6/Qwen4-35B-A3B (Q8_0 fits the MI210) or DS41F (IQ2 copy ~130 GiB > 64/128 GiB). The Qwen4 MI210 slowdown (0.467x vs Qwen3.6 at np=1 d1k) is the open all-HBM PLE ablation, which fits without any correction scheme. | K9 |
| D5-W1B-04 | intake-3515 | Note for any MI210 IQ2-expert decode path: IQ2 matvec kernels copy a 2-8 KB grid into LDS per workgroup, which dominates on 512-input expert rows (source: IQ2_S down 55 us vs Q2_K 9 us on B580); check the HIP mmvq IQ2_XXS/IQ2_S path with the 256x8 expert shapes in test-backend-ops perf before choosing IQ2 over Q2_K. | K8 |
| D5-W1C-01 | intake-3517 | Prototype an nth-independent CPU FA split-KV: chunk count fixed (e.g. 192 chunks, divisible by 24/48/96, or a fixed chunk length) and merged in chunk order, so boundaries depend on kv_active only (ops.cpp:14105 @ 32a68f0 today uses ceil(kv_active/nth)). Gate ladder: (1) logits md5 identical at 24T/48T/96T on Q38FN UD-IQ4_XS d32k np1 and MTP verify D4; (2) test-fa-rowexact passes; (3) tg within -1% of current split-KV per lane (ABBA n>=3). | P18 / CPU-FA-SPLITKV-NTH-INVARIANT-1 |
| D5-W1C-02 | intake-3517 | Add a unit test that pins bitwise equality of the Q8_0 x86 vec_dot variants that nth can select (nrc=1 AVX-512 VNNI path, nrc=2 2x2 path, tinyBLAS Q0 for n>=2) on random blocks, plus a mul_mat thread sweep (nth 1/24/48/96, FA split-KV off) asserting identical output bytes. | P18 / CPU-LOGIT-HASH-DETERMINISM-PROBE-1 |
| D5-W1C-03 | intake-3517 | Do not port the A5 one-rounding-per-block Q8_0/Q4 dot to ggml-cpu: accuracy-only (author 12-20% lower mean error vs f64), no decode speed on a BW-bound path, and it changes every logit, forcing a re-baseline of all bit-exact receipts. | K8 |
| D5-W1C-04 | intake-3516 | No port. Record that ea7512b's lever (keep K+1<=4 MTP verify on split-KV decode attention at >=512 ctx) is already covered by HIP vec FA parallel_blocks + combine on MI210 and by CPU split-KV for verify rows (GGML_CPU_FA_SPLIT_KV_MAX_N). | K8 |
| D5-W1C-05 | intake-3517 | Watch the announced follow-up VNNI PR (author's fork claims 1.5-2.6x prompt on Zen 4/SPR) for its block-sum VNNI kernel; re-read only if it reports prompt throughput above llama.cpp on the same host. | M14 |
| D5-W1D-01 | intake-3521 | Answer note-12: record in-house adapter build cost as ~93 B300-hours wall-GPU per adapter (200 steps x 7 min x 4 GPUs) on hardware (B300, FP8-class) not in this host, and token cost as a 0.2-1.8M/step range, not the 1.1-1.8M point estimate; recommend adopt-published-adapter + BF16 merge path over in-house training. | K7 |
| D5-W1D-02 | intake-3521 | Verify the Inkling-2-Mini-codex-adapted-GGUF Q8_0 file size (card says ~28 GB vs ~290 GB expected for 276B) via HF file listing before any download or planning. | P15 / HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1 |
| D5-W1D-03 | intake-3521 | Re-poll the Qwen4 harness-adapter live api/state when adapter checkpoints or evals appear; treat the inline thread's eval and progress claims (intake-3535) as unverified author claims until then. | M11 |
| D5-W1E-01 | intake-3525 | Run an 8-rollout x ~10-group SMOKE of the in-house loop first (rollout on llama.cpp Q8_0 + F16 LoRA, rescoring on MI210 PyTorch) and measure: seconds per group (collection vs optimization), completion tokens/group, and per-turn /logprob_llama - logprob_torch/ drift against intake-3525's 0.2-nat rule, before committing the 50-group run. | P15 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1 |
| D5-W1E-02 | intake-3525 | Define the held-out readout as 150 tasks (not 100) with paired seeds, bootstrap CI over task sources, and a pre-registered rule: go only if the paired CI LOWER bound >= +5 pp and point >= +10 pp; if the admissible-task pool cannot supply 150 held-out + 30 train, record the shortfall and expected CI half-width (~+/-8 pp at n=100 from intake-3524's +/-6.7 at n=150). | P15 / HARNESS-ADAPTER-LOCAL-PILOT-1 |
| D5-W1E-03 | intake-3525 | Preflight the stack pieces the pilot needs that are not evidenced here: (a) LFM3 arch support in the frozen-production-adjacent experimental llama.cpp, (b) a ROCm PyTorch + PEFT env on MI210 with LFM3 conv-layer fallback (HF run needed a patched causal_conv1d), (c) per-token logprob + exact token-id capture from llama-server. | P15 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1 |
| D5-W1E-04 | intake-3539 | Adopt intake-3539's TITO capture contract (exact prompt/completion token IDs + per-token logprobs + loss mask) as the schema for the in-house llama.cpp rollout recorder. | P15 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1 |
| D5-W1E-05 | intake-3537 | Do not pursue bitwise rollout/trainer matching for the pilot; log the drift distribution (mean/max /dlogp/ per turn) as a measured number instead and revisit only if drift exceeds the 0.2-nat replay rule on >50% of turns. | K7 |
| D5-W1F-01 | intake-3526 | Offline probe: replay NoteTaker's suffix-return advantage (rl/advantage.py logic, ~30 lines) on existing orchestrator episodic logs (strategy_store / raw-log) to test whether 'later-task payoff' credit differs from next-task credit on our data; CPU only, no training. | M15 |
| D5-W1F-02 | intake-3526 | Do not schedule an SFT+RL notebook-writer run; record 70 h x 8 H200/benchmark as the cost anchor. | K9 |
| D5-W1F-03 | intake-3540 | If D5-W1F-01 proceeds, clone read-only and port rl/advantage.py + tests/test_notetaker.py advantage cases; do not run the Slime stack. | M15 |
| D5-W1F-04 | intake-3527 | Smallest probe: take an existing EV/AutoPilot best-of-N pool with deterministic pass/fail labels, compute (a) public-filter-only choice, (b) per-generator pass-rate prior, (c) perfect-chooser headroom; only if headroom >= ~5 pp run the local-judge arm on a quarter lane. Report gain next to headroom. | M17 |
| D5-W1F-05 | intake-3528 | Add per-rollout (task, success, completion tokens, wall time, truncation) logging to the first 30x8 LFM3 pilot pass; run offline replay of uniform vs 2-wave token-priced allocation and report zero-gradient-group share and failed/success length ratio. Adopt a live allocator only if >=30% of groups are degenerate AND failure/success wall-clock ratio >=2. | P15 / HARNESS-ADAPTER-LOCAL-PILOT-1 |
| D5-W1G-01 | intake-3543 | Run the offline top-r correction KLD probe (CPU only, no MI210 grant): Qwen3.6-35B-A3B base arm = IQ2_XXS/Q2_K expert copy, high arm = Q4_K_M (README reference) and Q8_0; masked double mul_mat_id so the router's top-r (r=0,1,2,3, plus a RapidMoE-style score-threshold arm) take the high copy; KLD on 10,240 tok wiki.test.raw with the A/A floor; stop-on-answer if r=3 KLD <= 0.4x the r=0 KLD (README ratio is 0.020/0.064=0.31), stop-on-futility at the 5,120-token look if r=3 gives <25% relative KLD reduction. | P19 / MOE-TOPR-CORRECTION-KLD-PROBE-1 |
| D5-W1G-02 | intake-3543 | Only if D5-W1G-01 passes: gfx90a microbench of one per-layer GPU<->CPU activation round trip (pinned buffer + flag, hipLaunchHostFunc vs polling) with two samples during load; need <= ~50 us/layer to keep sync under ~20% of decode as in RapidMoE Sec 4.2. | M12 |
| D5-W1G-03 | intake-3543 | Record in the DS41 evaluation that no resident-base residual scheme fits a 64 GB MI210 for DS41 (~214 GB at 1.75 bpw, ~252 GB at 2.06 bpw, derived from the 519 GB MXFP4 file) and that the measured pure-CPU 96T np=1 20.65 tok/s outranks the hybrid arms already run; keep DS41-W-57 scoped to attention/shared/MTP offload. | K9 |
| D5-W1G-04 | intake-3544 | Keep low-rank HBM-resident compensators (rank 16-32, ~1-3% of expert bytes) as the alternative arm in D5-W1G-01 only if the CPU-recompute arm fails the sync gate. | K9 |
| D5-W1G-05 | intake-3545 | Close the Qwen4-35B-A3B '>64 GB' question: finish the already-open all-HBM PLE ablation in QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 (PLE IQ4_NL 11.52 GB on HBM on top of 37.09 GiB peak fits 64 GB) instead of any offload mechanism; the 0.467x np=1 d1k slowdown is host-mmapped PLE sync, not expert bandwidth. | K9 |
| D5-W1H-01 | intake-3530 | After EA-POOL-SCREEN files its verdict: if it says 'scoring' (pooled/ChunkEA arms beat random-span), add one arm = a write-time learned router probe for the 16 global layers of Qwen3.8-27B: per (layer, KV group) logistic W_R on the layer input x_t, trained offline on the frozen model with Ark's sampled-query objective turned into a keep label (key's share of attention mass from /Q/=10 sampled later queries, captured with the dense-teacher sampler in scripts/lsa/lsa_pca_capture.py), scored on the same AM-PORT-2B 60 items at keep 0.8/0.5 versus EA. If the verdict is 'mechanics', do not build it: a router without Ark's fold cannot fix eviction; the fold's training-free analog is AM's beta/value refit (AM-PORT-4). | M13 |
| D5-W1H-02 | intake-3530 | When goombalab/ark publishes code, read the packed-attention decode kernel and the log-space linear prefill/decode kernels and record (a) whether intra-chunk scores run as max-shifted matmuls (MFMA-portable on gfx90a) or per-element logsumexp, and (b) the ragged per-group work partition; no port before that. | M13 |
| D5-W1H-03 | intake-3546 | Record Raven as architecture knowledge only (RSM routing/forgetting decomposition; NIAH-3 collapse at 32K as the fixed-state limit that justifies Ark's KV cache). No build, no run. | K9 |
| D5-W1H-04 | intake-3529 | Record Hybrid-Recast (intake-3529, PDF-only, stays stage1-unverified) as knowledge only: no local conversion, and cite none of its figures or mechanisms until a verifiable read exists. | K9 |
| D5-W1I-01 | intake-3518 | Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 case list with TensorLean's upstream bug triggers: ne>=2^31 offset-overflow shapes, split-KV num_splits==1 + NaN-poisoned outputs, zero-length (seqlen_q/k==0, empty page table, head_dim==0), all -inf leading block rows, varlen with seqused only. | P18 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 |
| D5-W1I-02 | intake-3533 | Add a bounded CPU probe row: Dasheng-0.6B + Qwen3-8B L-3 states + closed-form ridge on AudioCaps (1,200 fit / 100 test, 100-way R@5, shuffled control, 3 seeds), pass bar R@5 >= 40% and shuffled <= 8%; stop-on-futility if R@5 < 15% after seed 1. | M18 |
| D5-W2A-01 | intake-3547 | Amend D5-W1A-01 (dashboard chain_timeline strip): draw our own two-lane before/after strip in Figure 3's visual grammar (kernel bars, ghost outline for removed dispatches, 'saved' bracket) but (1) no 'launch gap' and no 'setup before wait' fills, (2) x-axis in measured us from a rocprofv3 kernel_trace window with n, (3) bracket labeled with measured saved_us and n, (4) do not copy vLLM's JS constants (abstract, internally inconsistent units). The gfx90a 'replacement for PDL' shown is (a) fusion (N bars collapse to 1) and persistent-kernel prefetch only as a shorter dur; not (b) a launch attribute. | P16 / AMD-AI-LAB-CHAIN-TIMELINE-1 |
| D5-W2A-02 | intake-3548 | Correct D5-W1A-05's premise and replace its census with a timing: on llama-server @ v11 the target verify sampler runs on the CPU (server-context.cpp:2876-2877 @ 32a68f07a); only the draft top-k(10) is backend-offloaded (speculative.cpp:907-912, common.h:339). Fold into SPEC-GRAM.1 part (1) (speculative-decoding.md:115 @ d6f22d3): time the full CPU sampler step at verify batch n_max+1 (vocab 248320, T 1.0, top-k 20, top-p 0.95) on Qwen3.8-27B+DFlash2 np1 (MI210) and Qwen3.6-35B-A3B MTP (CPU 24T), plus logits D2H bytes and us per step from an existing rocprofv3 trace. Stop rule: sampler + D2H < 1% of step -> close knowledge_only. | P19 / SPEC-VERIFY-CPU-SAMPLER-TIMING-1 |
| D5-W2A-03 | intake-3548 | Conditional on D5-W2A-02 >= 3% of step: port the hierarchical-maxima exact top-k/top-p (levels max-16/max-256, 512-bin histogram tier pick, 64-bit (ordered logit, index) keys, top-p mass from FP32 block sums + FP64 merge) as a ggml HIP backend sampler that emits compact (id, logit) lists for verify rows, and lift the server-context.cpp:2876 'multiple samples per batch' TODO. Launch plainly, one WG per CU (104 on MI210), never cooperatively. Gate: bit-exact kept sets vs CPU sampler on captured verify rows, PIT/KS gate (SPEC-PIT.1), then step-ms A/B. | M14 |
| D5-W2A-04 | intake-3549 | Record the answer to 'what replaces PDL on gfx90a': (a) fusion / persistent kernel with in-kernel prefetch before a barrier - the D5-W1A-04 route is the only one. (b) a HIP launch attribute: none documented; hipExtAnyOrderLaunch only drops ordering, has no wait/signal, and is noted unsupported on GFX9xx. (c) nothing: no. Keep ggml's PDL wrappers CUDA-only (common.cuh:119-134 @ 32a68f07a) and do not budget any launch-flag experiment. | K8 |
| D5-W2A-05 | intake-3548 | Record a persistent-kernel launch rule: vLLM measured that on ROCm a cooperative launch goes to a separate device queue and slowed every kernel of the following HIP-graph replays (+15.6% ITL at c1, ~20 us per call, MI355X), so it launches grid-barrier kernels plainly with one program per CU. Apply to any gfx90a persistent/grid-barrier kernel (Wave 14B-Fix style) and to the dormant cooperative backend-sampling softmax (softmax.cu:637-651 -> hipLaunchCooperativeKernel @ 32a68f07a). Before any use of hipLaunchCooperativeKernel on MI210, run a 2-arm microbenchmark (cooperative vs plain launch of the same kernel inside a replayed HIP graph, n>=20 replays) to see whether gfx90a shows the same queue penalty. | M14 |
| D5-W2B-01 | intake-3550 | CPU determinism receipt probe in Vosti Table-1 style on an experimental CPU build (never the frozen v11 store): same prompts (n>=20, kv>=512 and <512), greedy full-logit hash compared across nth in {24,48,96}, batch/ubatch sizes, and cold vs prefix-cache-warm; count bitwise-matched pairs / total, with FA split-KV on and off. Stop on first mismatch pair family (confirms) or on all-match at kv>=512 (overturns the code-reading finding). | P18 / CPU-LOGIT-HASH-DETERMINISM-PROBE-1 |
| D5-W2B-02 | intake-3554 | Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 with Racer's four blind-spot canaries for fused-vs-unfused HIP/CPU kernels: (1) poison-fill (NaN / 0xFF pattern) output and scratch buffers before launch, (2) red-zone guard bands around output allocations checked after launch, (3) boundary-value inputs at threshold equality and -inf rows, (4) below-tolerance mutation: seeded eps-level formula fault (e.g. +eps vs -eps) that the tolerance must still reject, using a float64 reference, plus self-comparison of one kernel across launch configs (split count / tile). | P18 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 |
| D5-W2B-03 | intake-3554 | Monitor for an AMDGCN-capable symbolic or bitwise equivalence checker (ingest arXiv 2609.11356 and 2609.19611 first); do not build a PTX-to-GCN port of Racer. | M14 |
| D5-W2C-01 | intake-3551 | Record the pilot-trainer decision: AsyncGRPOTrainer is vLLM-contract-bound; for 1-GPU MI210 + CPU llama.cpp rollouts use a minimal synchronous GRPO loop with trainer-side rescoring (intake-3525 design) rather than adopting AsyncGRPO; keep AsyncGRPO as the reference for staleness/importance-ratio semantics. | K7 |
| D5-W2C-02 | intake-3551 | If AsyncGRPO is still wanted: preflight whether generate_one_turn(prompt_ids) override plus llama-server token-id/logprob capture and a LoRA reload path can satisfy the trainer processed-logprob check (cost estimate; do not run). | M11 |
| D5-W2C-03 | intake-3552 | Do not build rollout-tree allocation into the 400-rollout pilot; revisit only if the pilot shows >50% zero-variance groups and the task pool grows well past 30. | M11 |
| D5-W2C-04 | intake-3553 | For the pilot, reuse base-model screening pass rates to drop tasks with pass rate 0 or 1 before training (filter_prompt-style), rather than implementing Pilot-Commit; log frac of zero-std groups as a futility look. | P15 / HARNESS-ADAPTER-LOCAL-PILOT-1 |
| D5-W2C-05 | intake-3556 | Fetch the PDF (aclanthology.org/2026.findings-emnlp.2050.pdf) and extract models, datasets and abstraction-library sizes before any design use; tie to the NoteTaker offline probe D5-W1F-01 as a retrieval-only baseline. | M15 |
| D5-W2D-01 | intake-3555 | Keep the Fujitsu PHOTON December press release (intake-3532) as monitor: when the release or a paper is fetchable, check its claims against the disclosure list in the verified critique (intake-3555): same-backbone quality, batch/concurrency/precision, and a GQA/MLA baseline. | M16 |
| D5-W2D-02 | intake-3555 | Record the TPM-vs-wall-clock caveat as a measurement-shape note: any vendor 'per GPU' multiple is not a serving number until batch, concurrency, precision are stated. | K9 |
| D5-W2D-03 | intake-3557 | Cheap head-importance probe (training-free): ablate each KV head of the 16 global layers on a frozen Qwen3.8-27B using a synthetic KV-retrieval probe and rank heads; use ranking as per-head keep-ratio prior for Expected Attention (after EA-POOL-SCREEN verdict). No distillation. | M13 |
| D5-W2D-04 | intake-3557 | Do not plan local conversion of any production model by this recipe; revisit only if a released converted checkpoint of a model we already serve appears. | K9 |
| D5-W2D-05 | intake-3558 | Knowledge only: add HAM next to Ark as 'jointly trained surprise-routed KV + RNN'; no local experiment. Revisit only if a released HAM checkpoint at >=7B or a conversion recipe appears. | K9 |
| D5-W3A-01 | intake-3567 | Record as settled: on the ROCm 6.2 MI210 stack the PDL replacement is (a) fusion or (b) a persistent kernel that prefetches before an in-kernel barrier; (b') two kernels on two CU-disjoint streams (hipExtStreamCreateWithCUMask) with an in-kernel producer flag is the same principle split across dispatches and is only deadlock-free with disjoint CU masks. No hipLaunchKernelEx, no programmatic attribute; the programmatic graph-edge enum has no device trigger. Budget no launch-flag or graph-edge PDL experiment. | K8 |
| D5-W3A-02 | intake-3567 | Re-check trigger: when the MI210 stack moves off ROCm 6.2, grep the installed hip_runtime_api.h for hipLaunchKernelEx, hipLaunchAttributeProgrammatic*, and a declared hipTriggerProgrammaticLaunchCompletion. Only if all three exist: a 30-minute probe on gfx90a of a two-kernel chain (producer trigger early, consumer prologue = weight load) in a captured graph, n>=20 replays, metric = consumer start minus producer end from rocprof timestamps (lower is better), stop on first replay showing no overlap. | M14 |
| D5-W3A-03 | intake-3559 | Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (autokernel-akx-program.md:L49 @ d6f22d3; HIP arm PASS 2026-12-04, CPU arm open) with a cross-config reduction-order canary. For each touched float-reduction op (SOFT_MAX, FLASH_ATTN_EXT, MOE_WEIGHTED_REDUCTION, RMS_NORM), run two or more launch configs of the same kernel (block size, split count / parallel_blocks, nth on CPU) on the paper's +L/-L/r cancellation inputs: r on an otherwise empty axis, the pair walked along it. Classify configs into bitwise classes by where r is absorbed. On gfx90a use fp16-NORMAL magnitudes (r >= 2^-14 with L scaled to keep r below half an ulp of fp32 at L), because MI200 fp16 MFMA flushes subnormals. Metric: number of bitwise classes per op versus configs that the keep gate treats as interchangeable (lower is better). Stop when every touched op is classified. Region: MI210 one slot plus one CPU quarter, minutes. | P18 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 |
| D5-W3A-04 | intake-3559 | Monitor for a code release of the AMDGCN bitwise-equivalence checker. If released: run it on hipcc --save-temps AMDGCN for gfx90a of the C27 FA and mmf (f16/bf16 MFMA) kernels in two configs each, and grade it against the D5-W3A-03 canary classes (sound = no over-merge). Skip MMQ int8 MFMA bodies: integer accumulation is exact, so only their float epilogues matter. | M14 |
| D5-W3A-05 | intake-3562 | Smallest adoption step for fused-vs-unfused HIP/CPU gates: add an output-location-targeted adversarial canary to AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1. For each fused op versus its unfused reference chain, pick locations = first/last element written by the first and last workgroup, wave64 boundary lanes 63/64 of workgroup 0 (CPU: first/last thread chunk and the 16-lane AVX-512 tail), first/last tensor element. For each chosen location, zero all inputs outside its read set and fill its read set with large-magnitude opposite-sign values (float64 reference), then compare at the gate tolerance. Prove it with a seeded off-by-one reduction bound (Dirigo Figure 2 class) that random inputs miss. Metric: seeded faults caught (higher better) and false positives on current champions (must be 0). | P18 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 |
| D5-W3B-01 | intake-3561 | Build the EPYC llama.cpp full-logit hash probe from Vosti's harness shape on an experimental CPU build (never the frozen v11 store): seeded token-id prompts (BOS first, no special ids), lengths straddling page/chunk boundaries (Vosti uses 33 lengths 17..8193 for batch, ubatch budgets 64..1024, prefill/decode lengths 257/8192/32768, 128 output tokens), relations batch (np slots, companions, fresh process singleton), chunk (-ub), prefill-vs-decode (teacher-forced prefill of prompt+y[:i]), cold vs warm prompt cache; add the EPYC axes nth 24/48/96 and split-KV chunk on/off. Compare every float32 bit of the full vocabulary row (sha256 per row, byte compare), require witnesses (positive cached-token count, observed batch>1, real chunking) else mark INVALID not PASS. Metric: matched pairs / total, higher better. Stop on first mismatch family; all-match at kv>=512 overturns the code-read chunk=ceil(kv_active/nth) claim. | P18 / CPU-LOGIT-HASH-DETERMINISM-PROBE-1 |
| D5-W3B-02 | intake-3560 | Add near-tie margin logging to the D5-W3B-01 probe at zero extra runs: at every step where the paired logits rows differ, record top1-top2 margin of the reference row and whether argmax changed, then report mismatches by margin bucket. This tests the MarginGate premise on our stack without adopting its policy. | P18 / CPU-LOGIT-HASH-DETERMINISM-PROBE-1 |
| D5-W3B-03 | intake-3563 | For the pilot, record the following in the pilot spec: sample rollouts with temperature only (top_k=0, top_p=1, no min_p) or log the truncation mask, because the blog's Source-2 mismatch makes the importance ratio undefined for masked tokens; and have the trainer rescore old-policy logprobs itself (llama.cpp Q8_0 CPU sampler logprobs and PyTorch bf16 trainer logprobs differ), carrying an explicit per-sample policy-version tag. | P15 / HARNESS-ADAPTER-LOCAL-PILOT-1 |
| D5-W3B-04 | intake-3563 | Do not adopt any of the 16 libraries for the 2-day pilot. Keep Atropos (HTTP environment-server, single-GPU PyTorch trainer, peft LoRA adapter-only sync) as the only shim candidate; estimate, do not build, the llama-server adapter. | M11 |
| D5-W3B-05 | intake-3564 | Write the harness adapter's rollout log in TrainingTrace shape (node_id, prompt_token_ids, completion_token_ids, per_token_logps, loss_mask) so pilot data is portable to HarnessAsyncGRPOTrainer or a custom GRPO loop later; do not adopt the trainer for the pilot. | P15 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1 |
| D5-W3B-06 | intake-3565 | Smallest G&A probe for the 27B (analysis only, no EA change): forward-only head ablation on the 16 global layers using 64 seeded KV-retrieval prompts of 20-30 pairs (no-trailing-space answer scoring). Stage 1 layer screen: ablate whole layer, 16 configs. Stage 2: per-head ablation inside the top 4 layers (about 96 heads if 24 query heads per layer, count unverified). Output: per-head accuracy drop table. Then add ONE arm to a future EA-POOL-SCREEN-style row: protect top-k G&A heads from eviction (or give them a larger keep budget) vs uniform, on the AM-PORT-2B 60-item harness. Futility look: if the top 4 layers' heads each drop accuracy less than 5 points when ablated, G&A concentration is absent on the GDN hybrid and the arm is dropped. | M13 |
| D5-W4A-01 | intake-3568 | Pilot plan: adapt the file-based sync contract (trainer writes versioned adapter dir atomically; rollout server loads by path; versioned names so no cache mixes policies) with a llama-server SHIM, not TRL AsyncGRPO. Rollout server must be restarted per version or an experimental-branch /lora-adapters load-by-path patch built; estimate cost before choosing. | M11 |
| D5-W4A-02 | intake-3568 | Log per-token old-policy logprobs and token ids from llama-server (n_probs>=1 + post_sampling_probs=false for raw logprob, return_tokens=true) and verify trainer-side rescoring ratio ~1 on a fixed set before any RL step; ratio-near-1 here came from same-engine serving and does not transfer. | P15 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1 |
| D5-W4A-03 | intake-3568 | Adopt the metrics-driven bottleneck diagnostic (rollout_wait_s, backpressure_s, queue occupancy) in any sync pilot loop | K7 |
| D5-W4A-04 | intake-3569 | If a full-weight (non-LoRA) RL run is ever proposed, estimate Q8_0 block-change fraction from real consecutive checkpoints (measure, don't assume 27.5%) before building a delta shim | M11 |
| D5-W4B-01 | intake-3570 | Add a numeric-class column to the AK keep gate at AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (autokernel-akx-program.md:L49 @ d6f22d3). Every touched HIP op leg gets one class. (a) INT-EXACT (i8 MFMA core, dequant to_float/GET_ROWS): bit-exact against the CPU scalar reference. (b) FMA-CHAIN (f32/f64 MFMA, VALU fma): bit-exact against CPU only with a matched-order reference, otherwise envelope. (c) FTZ-MULADD (f16/bf16 MFMA): bit-exact against the pinned GPU champion config, plus an FTZ-aware envelope against CPU. Extend the D5-W3A-03 cross-config canary with the bf16 vs bf16_1k instruction switch (mma.cuh:L1286 vs L1293 @ 32a68f0) as a config dimension. Keep every probe product and every C value FP32-normal (>=2^-126), not just the fp16 inputs. | P18 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 |
| D5-W4B-02 | intake-3570 | Bounded probe of FA P-tail FTZ bias on the default v11 HIP verify-attention path. fattn-gqa-verify RF7/PREC=0 stores p=exp(s-m) as _Float16 for f16 MFMA P*V, while row-sum l adds f32 p (fattn-gqa-verify.cu:L250-252, L305 @ 32a68f0). Any p < 2^-14 is fp16-subnormal and is flushed by gfx90a MFMA_F16, so the numerator drops mass the denominator keeps: a one-sided shrink of /O/ (engineering inference). Gate 1 (CPU only, minutes): on real Q*K logits from a recorded 32K and 128K prompt, or a llama-eval-callback dump, compute per row the fraction of l contributed by p < 2^-14. Gate 2 (one GPU op case, about 10 min) runs only if the median row fraction is >= 1e-4: FLASH_ATTN_EXT with those logits, PREC=0 vs PREC=1 vs CPU, metric = mean signed relative error of /O/ (lower is better). Gate 3 runs only if gate 2 exceeds the A/A floor: KLD at 32K. Stop on futility if gate 1 gives a fraction < 1e-6 on all shapes. | P18 / FA-VERIFY-P-TAIL-FTZ-PROBE-1 |
| D5-W4B-03 | intake-3570 | Extend AKX-ALL-31.QDEC (autokernel-akx-program.md:L424 @ d6f22d3) in two ways. (i) Add an offline zero-GPU count: over the enumerated (code x scale/min) space of every served type, count the dequantized values with /x/ < 2^-14. gfx90a MFMA_F16 flushes these on the f16-MFMA routes (Q8_MF=2/4 in-register dequant, ggml-cuda.cu:L2382-2384 @ 32a68f0; FA V dequant in gv7). (ii) Make the HIP mul_mat identity bound FTZ-aware for those routes by reusing fp16_ftz_aware_k_scaled_oracle from EXL3-MFMA-FP16-ENV-1 (quantization-and-low-bit.md:L67, L280). | P18 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 |
| D5-W4B-04 | intake-3570 | Read the MMA-Sim CDNA2 model and its tests/equivalence/test_<arch>.py (MIT; install pip mmasim in an isolated venv after reading it). Then run the CDNA2 equivalence test on our MI210 to confirm MI210 = MI250X numerics. Estimated about 1 h of GPU in one granted slot. Stop on answer: pass or fail. If it passes, adopt MMA-Sim as the CPU-side instruction oracle for f16/bf16/f32 MFMA unit tests in the keep gate. | P18 / MMASIM-CDNA2-MI210-EQUIV-1 |
| D5-W4B-05 | intake-3571 | Knowledge only: record in the EXL3/FTZ evidence that the vendor confirms MI200 MFMA_F16/BF16/BF16_1K FTZ, and that the MIOpen alt-impl flags are convolution-only and inapplicable to ggml HIP. Fix-lever preference on gfx90a: input scaling or the f32 MFMA route ahead of an fp16 to bf16 cast. | K8 |
| D5-W5A-01 | intake-3572 | Add 3572 as the second, independent, MI210-validated source behind the FTZ-MULADD class (group 4 for f16/bf16_1k, 2 for plain bf16; flush after every op) in the numeric-class column of the keep gate; note scope limits (fp16/bf16 only). | P18 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 |
| D5-W5A-02 | intake-3573 | Make the D5-W4B-04 run concrete: isolated venv with ROCm PyTorch>=2.9 + ninja + mmasim 2.1.2 + mmasim-kernels; run tests/equivalence/test_amd_cdna2.py with trials raised (e.g. 10000) on one MI210 slot; if it passes, adopt MMA-Sim as CPU-side MFMA oracle for the FTZ-MULADD keep-gate leg. Add targeted FTZ-boundary vectors from 3572. | P18 / MMASIM-CDNA2-MI210-EQUIV-1 |
| D5-W5A-03 | intake-3573 | Keep i8 MFMA (MMQ) legs on INT-EXACT enumeration; MMA-Sim has no i8 model. | K8 |
| D5-INT-01 | integrator Stage-2 finding (validate_intake.py L847-874, 2026-12-05) | Fix write_anchor_marks so replacing a block-style anchor_mark also removes its child lines, with a regression test; memoise extraction so a full anchor check is not about 35 minutes. | P17 / INTAKE-ANCHOR-MARK-ORPHAN-FIX-1 |
| D5-INT-02 | integrator Stage-2 finding (data/serving_scoreboard.json vs catalog.json, 2026-12-05) | Fix the AMD AI Lab exporter drift (8 levers / 6 eras in the scoreboard vs 28 / 12 in the catalog) before any new lever field; add a count-drift test. | P16 / AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1 |
| D5-OP-D4 | operator decision D4 (Dec 5 Stage-3 review, 2026-12-06) | File an exploratory box that scopes an own-harness Qwen4-35B-A3B RL adapter run (QLoRA, PLE on host, the pilot's synchronous loop) and projects its 120-step wall time from the pilot's measured seconds-per-step, gated on the local pilot. | P15 / HARNESS-ADAPTER-QWEN4-OWN-RL-EXPLORE-1 |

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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P16/P19: dashboard strip and trace receipts (P16) plus hyper-connection fusion sizing (P19)."
   ]
  },
  {
   "id": "intake-3514",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, K9: architecture/capacity knowledge, no immediate consumer."
   ]
  },
  {
   "id": "intake-3515",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, M12: dormant until the CPU-only KLD probe passes."
   ]
  },
  {
   "id": "intake-3516",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, K8: settled kernel/numerics answer, no separate work."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P18: CPU logit-hash probe and split-KV prototype."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P18: AK keep-gate canaries and numeric classes."
   ]
  },
  {
   "id": "intake-3519",
   "integration_disposition": "declined",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, none: relevance low (operator note 5: nothing in the kernel path transfers); not dived; no figure cited."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P19: PR #33702 forward-port box."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P15: routed to the harness-adapter boxes in harness-program.md."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P15: routed to the harness-adapter boxes in harness-program.md."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P15: routed to the harness-adapter boxes in harness-program.md."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P15: routed to the harness-adapter boxes in harness-program.md."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P15: routed to the harness-adapter boxes in harness-program.md."
   ]
  },
  {
   "id": "intake-3526",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, M15: dormant until a MemRL credit-assignment design starts."
   ]
  },
  {
   "id": "intake-3527",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, M17: dormant until an EV/AutoPilot selection uses an LLM judge."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P15: routed to the harness-adapter boxes in harness-program.md."
   ]
  },
  {
   "id": "intake-3529",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, K9: architecture/capacity knowledge, no immediate consumer."
   ]
  },
  {
   "id": "intake-3530",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, M13: dormant until EA-POOL-SCREEN scores or Ark code ships."
   ]
  },
  {
   "id": "intake-3531",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, M13: dormant until EA-POOL-SCREEN scores or Ark code ships."
   ]
  },
  {
   "id": "intake-3532",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, M16: PHOTON watch (December release unreachable; only the July critique verified)."
   ]
  },
  {
   "id": "intake-3533",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, M18: dormant until the multimodal track schedules an audio probe."
   ]
  },
  {
   "id": "intake-3534",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, K9: architecture/capacity knowledge, no immediate consumer."
   ]
  },
  {
   "id": "intake-3535",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, M11: dormant adapter-ecosystem trigger (inline/unverified claims cited by no plan number)."
   ]
  },
  {
   "id": "intake-3536",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, K8: settled kernel/numerics answer, no separate work."
   ]
  },
  {
   "id": "intake-3537",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, K7: drift is measured, not matched bitwise; carried as the basis of the P15 preflight."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P15: routed to the harness-adapter boxes in harness-program.md."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P15: routed to the harness-adapter boxes in harness-program.md."
   ]
  },
  {
   "id": "intake-3540",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, M15: dormant until a MemRL credit-assignment design starts."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P15: routed to the harness-adapter boxes in harness-program.md."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P15: routed to the harness-adapter boxes in harness-program.md."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P19: CPU-only top-r expert-correction KLD probe."
   ]
  },
  {
   "id": "intake-3544",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, K9: architecture/capacity knowledge, no immediate consumer."
   ]
  },
  {
   "id": "intake-3545",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, K9: architecture/capacity knowledge, no immediate consumer."
   ]
  },
  {
   "id": "intake-3546",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, K9: architecture/capacity knowledge, no immediate consumer."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P16: visual-form-only reuse in AMD-AI-LAB-CHAIN-TIMELINE-1."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P19: CPU verify-sampler timing box."
   ]
  },
  {
   "id": "intake-3549",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, K8: settled kernel/numerics answer, no separate work."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P18: CPU full-logit hash determinism probe design."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P15: routed to the harness-adapter boxes in harness-program.md."
   ]
  },
  {
   "id": "intake-3552",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, M11: dormant adapter-ecosystem trigger (inline/unverified claims cited by no plan number)."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P15: routed to the harness-adapter boxes in harness-program.md."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P18: AK keep-gate canaries and numeric classes."
   ]
  },
  {
   "id": "intake-3555",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, M16: PHOTON watch (December release unreachable; only the July critique verified)."
   ]
  },
  {
   "id": "intake-3556",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, M15: dormant until a MemRL credit-assignment design starts."
   ]
  },
  {
   "id": "intake-3557",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, M13: dormant until EA-POOL-SCREEN scores or Ark code ships."
   ]
  },
  {
   "id": "intake-3558",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, K9: architecture/capacity knowledge, no immediate consumer."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P18: AK keep-gate canaries and numeric classes."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P18: CPU full-logit hash determinism probe design."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P18: CPU full-logit hash determinism probe design."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P18: AK keep-gate canaries and numeric classes."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P15: routed to the harness-adapter boxes in harness-program.md."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P15: routed to the harness-adapter boxes in harness-program.md."
   ]
  },
  {
   "id": "intake-3565",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, M13: dormant until EA-POOL-SCREEN scores or Ark code ships."
   ]
  },
  {
   "id": "intake-3566",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, K8: settled kernel/numerics answer, no separate work."
   ]
  },
  {
   "id": "intake-3567",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, M14: ROCm-upgrade re-check trigger."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P15: routed to the harness-adapter boxes in harness-program.md."
   ]
  },
  {
   "id": "intake-3569",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, M11: dormant adapter-ecosystem trigger (inline/unverified claims cited by no plan number)."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P18: MFMA numeric classes, MMA-Sim MI210 equivalence and the verify-attention FTZ probe."
   ]
  },
  {
   "id": "intake-3571",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, K8: settled kernel/numerics answer, no separate work."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P18: MFMA numeric classes, MMA-Sim MI210 equivalence and the verify-attention FTZ probe."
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
    "Combined Dec 5/Dec 6 Stage-3 plan (research/deep-dives/intake-20261206-dec6/stage3-plan.md), Dec 5 part, P18: MFMA numeric classes, MMA-Sim MI210 equivalence and the verify-attention FTZ probe.",
    "Operator decision D1: claim 2 narrowed to \"the CDNA2 equivalence test compares raw bits and raises on the first mismatch\" (tests/equivalence/test_amd_cdna2.py:8-17 @ b953d74); recorded in claim_corrections at Stage 4."
   ]
  },
  {
   "id": "intake-3574",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/kernel-champion-and-promotion.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3574-00 map to boxes HIP-MMVQ-MMQ-GFX90A-CROSSOVER-1"
   ]
  },
  {
   "id": "intake-3575",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/autokernel-akx-program.md",
    "handoffs/active/kv-cache-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3575-00, D6-3575-01, D6-3575-03 map to boxes AKX-FTZ-DENORMAL-RULE-1, KV-ATTN-SHARE-RECEIPT-1, KV-OCTAVE-OFFLINE-QUALITY-1"
   ]
  },
  {
   "id": "intake-3576",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/quantization-and-low-bit.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3576-00 map to boxes EXL3-SAGE-KHIST-FIXTURE-1"
   ]
  },
  {
   "id": "intake-3577",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/quantization-and-low-bit.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3577-00 map to boxes EXL3-SAGE-KHIST-FIXTURE-1"
   ]
  },
  {
   "id": "intake-3578",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: monitor M2, M3 with a stated trigger; no task filed"
   ]
  },
  {
   "id": "intake-3579",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: monitor M2 with a stated trigger; no task filed"
   ]
  },
  {
   "id": "intake-3580",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/cpu-decode-roofline-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3580-00 map to boxes CPU-Q8-BATCH-THREAD-BYTE-EXACT-1"
   ]
  },
  {
   "id": "intake-3581",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/kernel-champion-and-promotion.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3581-00 map to boxes HIP-GRAPH-REUSE-TAIL-PROBE-1"
   ]
  },
  {
   "id": "intake-3582",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: monitor M9 with a stated trigger; no task filed"
   ]
  },
  {
   "id": "intake-3583",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/speculative-decoding.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3583-00 map to boxes MTP-DRAFTVOCAB-CTXROWS-AB-1"
   ]
  },
  {
   "id": "intake-3584",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: monitor M1, M8 with a stated trigger; no task filed"
   ]
  },
  {
   "id": "intake-3585",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/autokernel-akx-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3585-00, D6-3585-01 map to boxes AKX-ARTIFACT-BYTE-PIN-1, AKX-TASK-ACCEPTANCE-FILE-1"
   ]
  },
  {
   "id": "intake-3586",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: no actionable row; kept as context for the entries it relates to"
   ]
  },
  {
   "id": "intake-3587",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: no actionable row; kept as context for the entries it relates to"
   ]
  },
  {
   "id": "intake-3588",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: no actionable row; kept as context for the entries it relates to"
   ]
  },
  {
   "id": "intake-3589",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/quantization-and-low-bit.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3589-00 map to boxes GGUF-RECIPE-LAYER-PROXY-1"
   ]
  },
  {
   "id": "intake-3590",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/quantization-and-low-bit.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3590-00 map to boxes Q4K-HESSIAN-SCALE-REFIT-PROBE-1"
   ]
  },
  {
   "id": "intake-3591",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/autokernel-akx-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3591-00, D6-3591-01, D6-3591-02, D6-3591-04 map to boxes AKX-ADDR-ROTATION-TIMING-1, AKX-DISPATCH-ALLOWLIST-SCAN-1, AKX-HIDDEN-CASES-1, AKX-TASK-ACCEPTANCE-FILE-1"
   ]
  },
  {
   "id": "intake-3592",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/model-evaluation-queue.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3592-00, D6-3592-01, D6-3592-02 map to boxes QWEN4-MTP-HNORM-AB-1"
   ]
  },
  {
   "id": "intake-3593",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/speculative-decoding.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3593-00 map to boxes MTP-LMHEAD-SHARE-1"
   ]
  },
  {
   "id": "intake-3594",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/eval-tower-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3594-00 map to boxes EV-TTC-ADOPTION-RECEIPT-1"
   ]
  },
  {
   "id": "intake-3595",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: no actionable row; kept as context for the entries it relates to"
   ]
  },
  {
   "id": "intake-3596",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/eval-tower-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3596-00 map to boxes EV-TTC-ADOPTION-RECEIPT-1"
   ]
  },
  {
   "id": "intake-3597",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: monitor M3 with a stated trigger; no task filed"
   ]
  },
  {
   "id": "intake-3598",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/memory-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3598-00 map to boxes MEM-QWEN4-PLE-OVERLAY-PROBE-1"
   ]
  },
  {
   "id": "intake-3599",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/harness-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3599-00 map to boxes HARNESS-QWEN4-SAMPLER-AB-1"
   ]
  },
  {
   "id": "intake-3600",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/harness-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3600-00 map to boxes HARNESS-QWEN4-SAMPLER-AB-1"
   ]
  },
  {
   "id": "intake-3601",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: monitor M10 with a stated trigger; no task filed"
   ]
  },
  {
   "id": "intake-3602",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/kernel-champion-and-promotion.md",
    "handoffs/active/speculative-decoding.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3602-00, D6-3602-01 map to boxes HIP-GRAPH-SLOTMODE-KEY-DESIGN-1, SPEC-NP-ONOFF-CURVE-1"
   ]
  },
  {
   "id": "intake-3603",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/kv-cache-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3603-00 map to boxes KV-ATTN-SHARE-RECEIPT-1"
   ]
  },
  {
   "id": "intake-3604",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: monitor M3 with a stated trigger; no task filed"
   ]
  },
  {
   "id": "intake-3605",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/kv-cache-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3605-00, D6-3605-01 map to boxes KV-ATTN-SHARE-RECEIPT-1, KV-OCTAVE-OFFLINE-QUALITY-1"
   ]
  },
  {
   "id": "intake-3606",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: knowledge closure K1"
   ]
  },
  {
   "id": "intake-3607",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/quantization-and-low-bit.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3607-00 map to boxes Q4K-HESSIAN-SCALE-REFIT-PROBE-1"
   ]
  },
  {
   "id": "intake-3608",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/autokernel-akx-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3608-00 map to boxes AKX-HIDDEN-CASES-1"
   ]
  },
  {
   "id": "intake-3609",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/autokernel-akx-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3609-00 map to boxes AKX-TASK-ACCEPTANCE-FILE-1"
   ]
  },
  {
   "id": "intake-3610",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: monitor M2 with a stated trigger; no task filed"
   ]
  },
  {
   "id": "intake-3611",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/harness-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3611-00 map to boxes HARNESS-QWEN4-SAMPLER-AB-1"
   ]
  },
  {
   "id": "intake-3612",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: monitor M10 with a stated trigger; no task filed"
   ]
  },
  {
   "id": "intake-3613",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/kernel-champion-and-promotion.md",
    "handoffs/active/speculative-decoding.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3613-00, D6-3613-01 map to boxes HIP-GRAPH-SLOTMODE-KEY-DESIGN-1, SPEC-NP-ONOFF-CURVE-1"
   ]
  },
  {
   "id": "intake-3614",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/long-context-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3614-00 map to boxes KVC-GDN-SCORER-REPLAY-1"
   ]
  },
  {
   "id": "intake-3615",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/autokernel-akx-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3615-00, D6-3615-01 map to boxes AKX-MUTATION-KILL-TABLE-1"
   ]
  },
  {
   "id": "intake-3616",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: monitor M4 with a stated trigger; no task filed"
   ]
  },
  {
   "id": "intake-3617",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/long-context-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3617-00 map to boxes KVC-GDN-SCORER-REPLAY-1"
   ]
  },
  {
   "id": "intake-3618",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/long-context-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3618-00 map to boxes KVC-GDN-SCORER-REPLAY-1"
   ]
  },
  {
   "id": "intake-3619",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: knowledge closure K1"
   ]
  },
  {
   "id": "intake-3620",
   "integration_disposition": "knowledge_only",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: no actionable row; kept as context for the entries it relates to"
   ]
  },
  {
   "id": "intake-3621",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/quantization-and-low-bit.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3621-00 map to boxes Q4K-HESSIAN-SCALE-REFIT-PROBE-1"
   ]
  },
  {
   "id": "intake-3622",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/harness-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3622-00, D6-3622-01 map to boxes HARNESS-QWEN4-PROPERTY-ARMS-1, HARNESS-QWEN4-SAMPLER-AB-1"
   ]
  },
  {
   "id": "intake-3623",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/memory-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3623-00 map to boxes MEM-QWEN4-PLE-OVERLAY-PROBE-1"
   ]
  },
  {
   "id": "intake-3624",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/autokernel-akx-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3624-00 map to boxes AKX-FTZ-DENORMAL-RULE-1"
   ]
  },
  {
   "id": "intake-3625",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/autokernel-akx-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3625-00 map to boxes AKX-MUTATION-KILL-TABLE-1"
   ]
  },
  {
   "id": "intake-3626",
   "integration_disposition": "integrated",
   "handoffs_updated": [
    "handoffs/active/autokernel-akx-program.md"
   ],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: rows D6-3626-00, D6-3626-01 map to boxes AKX-NUMERIC-TIER-ELEMENT-BOUND-1"
   ]
  },
  {
   "id": "intake-3627",
   "integration_disposition": "monitor",
   "handoffs_updated": [],
   "handoffs_created": [],
   "disposition_evidence": [
    "Stage-3 plan research/deep-dives/intake-20261206-dec6/stage3-plan.md: monitor M6 with a stated trigger; no task filed"
   ]
  }
 ],
 "opportunity_reviews": {
  "P1": {
   "project_objective": "Verify-batch throughput for DFlash2 and MTP at np=4/8 on the MI210, and a measured gfx90a table for a possible upstream CDNA2 line (INF-88).",
   "implementation_ref": "handoffs/active/quantization-and-low-bit.md:L25,L100-L108; handoffs/completed/rocm-kernel-authoring.md:L353 @ 5d731fe; upstream ggml-cuda/mmvq.cu at fda623ac (read in dive d01)",
   "gap": "The fork routes ne11>=5 to MMQ for some types with mixed results and one launch per arm; the per-type sweep (EXL3-LB1c) was retired with the search loops; the nwarps box closed negative. No per-type crossover table exists for gfx90a, and upstream's new table covers gfx906 only.",
   "operational_change": "One forced-route sweep per type and width, then an end-to-end verify check and a KLD re-gate for flipped routes.",
   "benefit_direction": "Faster verify batches where MMQ wins; unchanged output quality is required because the two routes quantize activations differently.",
   "owner": "handoffs/active/kernel-champion-and-promotion.md",
   "execution_conditions": "Implementation: env-only switch on a lane branch cut from `champion/llama-cpp`. Probe: targeted paired A/B on a quiet MI210, permitted under op-ak-hold (no loop launch). Activation: any route change goes through the champion fold gates; an upstream PR needs the operator (INF-88 rules).",
   "closure_basis": "Immediate outcome retained as one inference box; a route change and an upstream PR stay behind their own gates."
  },
  "P2": {
   "project_objective": "Close the Wave 31 HIP-graph reuse break when the active slot count changes at np=4/8.",
   "implementation_ref": "progress/2026-12/2026-12-05-s1.md:L46,L71-L79; handoffs/active/speculative-decoding.md:L251-L257 @ 5d731fe",
   "gap": "Reuse breaks at llama-context.cpp:1850 and llama-graph.h:865-935 on a slot-count change, forcing a full rebuild; two pool attempts regressed np=4. Nobody has measured how much wall time the post-change tail costs, so the fix is unsized.",
   "operational_change": "Count and time first (tail probe); write a keyed-cache design only if the tail is at least 5% of wall time.",
   "benefit_direction": "Lower step time after a slot finishes; no change to outputs (graph replay only).",
   "owner": "handoffs/active/kernel-champion-and-promotion.md",
   "execution_conditions": "Implementation: host counters only for the probe; the design box is a document. Probe: two bursts per model on a quiet MI210. Activation: any cache change is a later box through champion gates.",
   "closure_basis": "Probe and gated design retained; building the cache is not in this plan."
  },
  "P3": {
   "project_objective": "Decide when speculation should be on at np>1 for the served MI210 models.",
   "implementation_ref": "handoffs/active/speculative-decoding.md:L100-L101,L263-L265,L383-L386; progress/2026-12/2026-12-05-s1.md:L71-L79 @ 5d731fe",
   "gap": "Lane data has np=4 budget arms slightly under baseline and a controller replay marked no-go, but no spec-on/off pair at each np. JS2's released code uses a manual threshold, so it offers no profiler to borrow.",
   "operational_change": "One ABBA on/off curve over np per model, ending in a one-line rule.",
   "benefit_direction": "Higher aggregate throughput at np above the crossover by turning speculation off; lossless either way.",
   "owner": "handoffs/active/speculative-decoding.md",
   "execution_conditions": "Implementation: none (existing flags). Probe: MI210 serving window. Activation: a recipe change goes through the stack-change package.",
   "closure_basis": "Immediate outcome retained as one inference box."
  },
  "P4": {
   "project_objective": "Decide whether any smaller KV format or shared-KV drafter is worth port work on the MI210 long-context lanes.",
   "implementation_ref": "handoffs/active/CURRENT-CAMPAIGN.md:L31; handoffs/active/long-context-program.md:L94 @ 5d731fe; vLLM PR 59774 at 678cc6e (read in dives d02, w2a)",
   "gap": "The served cache is q8_0 K with q4_0 V. The share of step time and bytes that KV reads take at d64k-d128k is not recorded per model, and Qwen4 keeps KV in 10 of 40 layers. Octave's quality is shown on random data and in a design doc, not by a shipped real-K/V script.",
   "operational_change": "A share receipt from existing traces, then an offline CPU quality check with the PR's reference quantizer.",
   "benefit_direction": "Either a capacity gain at equal quality or a closed question; no kernel is written before both numbers exist.",
   "owner": "handoffs/active/kv-cache-program.md",
   "execution_conditions": "Implementation: none for the receipt; a K/V dump hook and numpy for the quality check. Probe: existing traces first, short rocprof runs only for missing cells; quality check runs on the Zen 5 host. Activation: a port is a monitor with a stated trigger.",
   "closure_basis": "Two boxes retained; the gfx90a and Zen 5 ports stay as monitor prose."
  },
  "P5": {
   "project_objective": "Give the EXL3 mixed-K dispatch path a real Qwen4 allocation to test against, and learn which tensor families a strong allocation protects.",
   "implementation_ref": "handoffs/active/quantization-and-low-bit.md:L80,L272 @ 5d731fe",
   "gap": "EXL3-5 mixed-K metadata was built against local fixtures; no real Qwen4 mixed-K pack has been read. The SAGE method is unpublished but the packs carry K per tensor.",
   "operational_change": "Header-only read of two public packs into a fixture and a histogram.",
   "benefit_direction": "Better test coverage for mixed-K dispatch and a prior for GGUF per-tensor type maps; no model quality claim.",
   "owner": "handoffs/active/quantization-and-low-bit.md",
   "execution_conditions": "Implementation: a reader script and one test. Probe: download only (about 41 GB of trunk shards). Activation: none.",
   "closure_basis": "Immediate outcome retained as one non-inference box."
  },
  "P6": {
   "project_objective": "Spend the GGUF recipe-search candidate budget well, and decide whether a requantization pass belongs after it.",
   "implementation_ref": "handoffs/active/quantization-and-low-bit.md:L264,L287,L297-L300 @ 5d731fe; llama.cpp ggml-quants.c at 4f96610ea3b7 (read in dive w3c)",
   "gap": "The search scores every candidate with full held-out KLD (10-25 minutes each) and has no cheap pre-filter. The quantizer uses a diagonal imatrix only; no test shows whether a block-Hessian refit helps at 4 bits.",
   "operational_change": "A layer-error proxy checked against KLD on the first 20 candidates, and a one-tensor same-bytes refit probe.",
   "benefit_direction": "Fewer full KLD runs per useful candidate; possibly lower error at identical bytes and kernels.",
   "owner": "handoffs/active/quantization-and-low-bit.md",
   "execution_conditions": "Implementation: eval-callback dump and an offline refit script. Probe: CPU host, plus scorer runs the search already does. Activation: a pre-filter or a requantization pass is adopted only on the stated thresholds.",
   "closure_basis": "Two boxes retained; FP4-specific methods and proxy search stay monitor prose."
  },
  "P7": {
   "project_objective": "Know whether CPU Q8_0 results are byte-identical across batch width and thread count, which CPU speculative verify and receipts assume.",
   "implementation_ref": "handoffs/active/cpu-decode-roofline-program.md:L163 @ 5d731fe; llm.asm at f9e1d34 (read in dive d05)",
   "gap": "The fork uses the same bias trick as llm.asm but no test records whether its float accumulation order is invariant to ne11 and thread count.",
   "operational_change": "One test with a scalar fixed-order reference and a batch x thread byte-compare sweep.",
   "benefit_direction": "A stated invariance property (or a named divergence) for the CPU lane; no speed change.",
   "owner": "handoffs/active/cpu-decode-roofline-program.md",
   "execution_conditions": "Implementation: a test file only. Probe: runs on the Zen 5 host without a model. Activation: none.",
   "closure_basis": "Immediate outcome retained as one non-inference box; porting the llm.asm kernel is not planned."
  },
  "P8": {
   "project_objective": "Decide whether a trimmed MTP draft head can become a default rather than an under-4k opt-in.",
   "implementation_ref": "handoffs/active/speculative-decoding.md:L30 @ 5d731fe; upstream commit 04b24aa5 (read in dive d10)",
   "gap": "The 32k sub-head gains at d1k and loses at d32k through lost acceptance; the lm_head share of a draft step is known for one profile only; upstream's d2t trim has no converter and no Qwen4 support.",
   "operational_change": "Measure the lm_head share first; if it can pay, add context rows and re-run the failing d32k cell.",
   "benefit_direction": "Faster draft steps at long context with acceptance preserved; target output unchanged (verify keeps the full head).",
   "owner": "handoffs/active/speculative-decoding.md",
   "execution_conditions": "Implementation: a small change to the sub-head row set. Probe: MI210 profile and Zen 5 ABBA. Activation: default change through the recipe package.",
   "closure_basis": "Two boxes retained, the second gated on the first."
  },
  "P9": {
   "project_objective": "Trust MTP acceptance numbers on Qwen4 and decide whether depth >= 2 is worth running.",
   "implementation_ref": "handoffs/active/speculative-decoding.md:L30,L263; handoffs/active/model-evaluation-queue.md:L233-L236,L362; progress/2026-12/2026-12-05-s2.md:L3-L12 @ 5d731fe; upstream commit 0a069810 (read in dive d10)",
   "gap": "The fork branched from v11 with a Dec 4 Qwen4 sync and probably lacks the hnorm change; the new loader is strict about tensor shape; Q38FN shares the graph with an unknown training convention.",
   "operational_change": "Presence check, shape dump, then a paired 40-prompt acceptance A/B per model with an old-binary fallback.",
   "benefit_direction": "Higher acceptance at draft positions 2 and 3 if the fix applies; no change to target output.",
   "owner": "handoffs/active/model-evaluation-queue.md",
   "execution_conditions": "Implementation: a two-hunk cherry-pick on a lane branch cut from `champion/llama-cpp`. Probe: MI210 and Zen 5 windows. Activation: adoption per model family through the fold gates.",
   "closure_basis": "Immediate outcome retained as one inference box."
  },
  "P10": {
   "project_objective": "Make the AutoKernel keep gate resistant to reward hacking and weak oracles before any search resumes.",
   "implementation_ref": "handoffs/active/autokernel-akx-program.md:L31,L49-L52,L148,L213-L229; handoffs/active/autokernel-loop.md:L223-L224; handoffs/active/holds.yaml (op-ak-hold, launch_only) @ 5d731fe",
   "gap": "The gate has bit identity, guard bands, source hardening, canaries and boundary/race seeds. It lacks a pre-declared hash-pinned acceptance file, a byte pin linking correctness to timing, a call-target allowlist, hidden cases, address rotation, mutation evidence beyond two families, a per-element numeric bound, and a written denormal rule.",
   "operational_change": "Eight boxes on the retained standalone gate library: five offline tooling boxes and three targeted device runs.",
   "benefit_direction": "Fewer false keeps; champions must keep passing with zero false rejects.",
   "owner": "handoffs/active/autokernel-akx-program.md",
   "execution_conditions": "Implementation: offline tooling and replays over retained receipts. Probe: three boxes need a quiet MI210 or Zen 5 for paired runs, permitted as targeted A/Bs. Activation: no search loop is launched; op-ak-hold stays in force.",
   "closure_basis": "Eight boxes retained; proof tooling is declined and scoring changes stay monitor prose."
  },
  "P11": {
   "project_objective": "Stop small-sample test-time-compute claims from driving ports or served-role changes.",
   "implementation_ref": "handoffs/active/eval-tower-program.md:L331; handoffs/active/speculative-decoding.md:L259 @ 5d731fe",
   "gap": "The greedy-noise receipt records device and sampling fields. It does not require paired n, an identity or rerun arm, a truncation-stratified result or wall-clock per correct answer.",
   "operational_change": "A receipt rule, a required-n calculator and one worked example on public traces.",
   "benefit_direction": "Adoption decisions that survive a rerun; no model change.",
   "owner": "handoffs/active/eval-tower-program.md",
   "execution_conditions": "Implementation: schema, scorer and test. Probe: offline on downloaded traces. Activation: the rule applies to future adoption claims.",
   "closure_basis": "Immediate outcome retained as one non-inference box; a loop port stays monitor prose."
  },
  "P12": {
   "project_objective": "Choose the default sampler and harness settings for the Qwen4 slot from our own measurements.",
   "implementation_ref": "handoffs/active/autopilot-program.md:L509; handoffs/active/eval-tower-program.md:L29; handoffs/active/harness-program.md:L81; handoffs/active/model-evaluation-queue.md:L233 @ 5d731fe",
   "gap": "Worker sampling is tuned for Qwen3.x (temperature 0.3). No lane measurement exists for Qwen4 sampling, the harness-sent temperature is not logged per call, and the reasoning-off template path is untested.",
   "operational_change": "A six-arm paired sampler A/B with a hang-rate screen, and three single-property harness arms on the existing client spike.",
   "benefit_direction": "Fewer hung calls and a defensible default; resolved rate must not fall.",
   "owner": "handoffs/active/harness-program.md",
   "execution_conditions": "Implementation: request-tap logging and config. Probe: after Qwen4 bring-up, in a serving window. Activation: defaults change through the orchestrator config review.",
   "closure_basis": "Two boxes retained, each gated on an existing box."
  },
  "P13": {
   "project_objective": "Find out whether KV compaction fails on hybrid models because of the scorer or the eviction mechanics.",
   "implementation_ref": "handoffs/active/long-context-program.md:L207-L212 @ 5d731fe; GateSight repo at 328b5e31ebed and KVsquared at 1d7d5bd (read in dives w2d, w3b)",
   "gap": "Expected Attention scored 1 of 32 at keep 0.8 on the hybrid 27B. The open screen separates scorer from mechanics but has no recurrent-aware scorer arm and uses uniform per-head budgets.",
   "operational_change": "A scorer-overlap stage on CPU, a KL screen, then keep-list injection on the 60-item harness with three arms.",
   "benefit_direction": "A compaction path that keeps quality on hybrids, or a clear statement that the scorer is not the cause.",
   "owner": "handoffs/active/long-context-program.md",
   "execution_conditions": "Implementation: signal capture hooks and a keep-list input to the compaction call. Probe: CPU for overlap; MI210 window for the 60-item stage. Activation: none in this plan.",
   "closure_basis": "Immediate outcome retained as one inference box gated on the existing screen."
  },
  "P14": {
   "project_objective": "Decide whether table-patch knowledge refresh is safe to evaluate on the Qwen4 slot.",
   "implementation_ref": "handoffs/active/model-evaluation-queue.md:L236 @ 5d731fe; Mubit patch files (read in dive d12)",
   "gap": "The n-gram table is host-resident and gathered at lookup, but no overlay path exists, and the patch's general-ability evidence is a 6-item suite on BF16.",
   "operational_change": "A lookup-time overlay plus a paired general-ability check; recall is not measured because the facts are not public.",
   "benefit_direction": "A reversible refresh mechanism if ability holds; a closed question if it does not.",
   "owner": "handoffs/active/memory-program.md",
   "execution_conditions": "Implementation: overlay on a lane branch cut from `champion/llama-cpp`. Probe: after Qwen4 bring-up. Activation: none; memory-lane use needs its own review.",
   "closure_basis": "Immediate outcome retained as one inference box; the recall check waits on the authors' fact set."
  },
  "M1": {
   "project_objective": "Octave-style 3-bit KV on gfx90a and Zen 5, and a multi-slot row-invariance check.",
   "implementation_ref": "handoffs/active/CURRENT-CAMPAIGN.md:L31 @ 5d731fe; vLLM PR 59774 at 678cc6e",
   "gap": "A gfx90a port needs two 16x16x16 int8 MFMA calls per 16x16x32 call and a normal-range V widening; about one week in vLLM or three to four in the fork.",
   "operational_change": "No task now. Trigger: the offline quality check passes at fewer bytes and the share receipt shows attention at or above 15% of step time at d128k, or a served context no longer fits in 64 GB; the row-invariance check is triggered by any multi-slot output mismatch report.",
   "benefit_direction": "Avoids port or training work until its deciding evidence exists.",
   "owner": "handoffs/active/kv-cache-program.md",
   "execution_conditions": "The immediate useful step is the measurement pair in the kv packet; a port before those numbers would be built on random-data quality only.",
   "closure_basis": "Closed with basis as an owned trigger; no checkbox and no index next action."
  },
  "M2": {
   "project_objective": "EXL3 quantizer on HIP, SAGE KLD comparison, n-gram gather cost, FP4 scale-search methods and proxy search.",
   "implementation_ref": "handoffs/active/quantization-and-low-bit.md:L264,L272,L287 @ 5d731fe",
   "gap": "The quantizer port is priced at 2-4 agent-days; card KLD figures lack a stated dataset; FP4 methods target formats the MI210 cannot run natively.",
   "operational_change": "No task now. Trigger: a decision to quantize Qwen4 to EXL3 in-house (quantizer port), a same-corpus BF16 reference for the SAGE packs (KLD), the one-tensor refit clearing 3% (scale-search methods), or 20 scored recipe candidates existing (proxy search).",
   "benefit_direction": "Avoids port or training work until its deciding evidence exists.",
   "owner": "handoffs/active/quantization-and-low-bit.md",
   "execution_conditions": "The cheap deciding steps are already boxes in the recipe packet and the fixture packet; the rest has no consumer until one of those triggers fires. The quantizer port is not blocked by upstream: it is unfunded until the lane needs its own EXL3 quant.",
   "closure_basis": "Closed with basis as an owned trigger; no checkbox and no index next action."
  },
  "M3": {
   "project_objective": "Drafter and loop follow-ups.",
   "implementation_ref": "handoffs/active/speculative-decoding.md:L254-L259,L263 @ 5d731fe",
   "gap": "A loop port is 3-5 engineer-days; drafter precision, copy-draft diagnostics, Spancast zero-shot and the DStreamer training recipe each need a run or training that current evidence does not justify.",
   "operational_change": "No task now. Trigger: a paired large-n result meeting the adoption receipt (loop port); the lm_head or draft-step share receipt showing the drafter above 10% of step time (precision A/B); the context-rows A/B passing (copy-draft diagnostic); agent prompts under 2k tokens becoming a served workload (Spancast); a funded DFlash2 retrain (acceptance-aligned recipe); a Qwen MTP checkpoint with a trimmed head appearing (d2t producer).",
   "benefit_direction": "Avoids port or training work until its deciding evidence exists.",
   "owner": "handoffs/active/speculative-decoding.md",
   "execution_conditions": "Each item's deciding measurement is already a box in another packet or depends on an external artifact; none is blocked only by upstream inaction.",
   "closure_basis": "Closed with basis as an owned trigger; no checkbox and no index next action."
  },
  "M4": {
   "project_objective": "AutoKernel scoring compute term and declared-versus-observed profile signature.",
   "implementation_ref": "handoffs/active/autokernel-akx-program.md:L31,L387-L388 @ 5d731fe",
   "gap": "The gap-closed score is descriptive only; a profile-signature field needs keeps to attach to.",
   "operational_change": "No task now. Trigger: the score being used to rank prefill GEMM candidates, or autonomous search resuming.",
   "benefit_direction": "Avoids port or training work until its deciding evidence exists.",
   "owner": "handoffs/active/autokernel-akx-program.md",
   "execution_conditions": "Search loops are retired, so no keep is produced that these fields could change; the hardening boxes cover what protects today's manual A/Bs.",
   "closure_basis": "Closed with basis as an owned trigger; no checkbox and no index next action."
  },
  "M5": {
   "project_objective": "Harness board re-runs for Qwen4.",
   "implementation_ref": "handoffs/active/harness-program.md:L81 @ 5d731fe",
   "gap": "The board is one external run per setup.",
   "operational_change": "No task now. Trigger: a new board release with Qwen4 re-runs or per-harness sampler disclosures.",
   "benefit_direction": "Avoids port or training work until its deciding evidence exists.",
   "owner": "handoffs/active/harness-program.md",
   "execution_conditions": "Our own A/B is the immediate step; the board is context.",
   "closure_basis": "Closed with basis as an owned trigger; no checkbox and no index next action."
  },
  "M6": {
   "project_objective": "Mubit fact recall on our stack.",
   "implementation_ref": "handoffs/active/model-evaluation-queue.md:L236 @ 5d731fe",
   "gap": "The 512 facts, prompts and the table-only patch are not public; a controlled study shows row-only writes generalize poorly to new question forms and that same-relation entities can pull a written target.",
   "operational_change": "No task now. Trigger: the authors releasing the fact set, or the overlay probe passing its ability check; the recall check must then score full answers, at least two unseen paraphrases per fact and a same-relation control set.",
   "benefit_direction": "Avoids port or training work until its deciding evidence exists.",
   "owner": "handoffs/active/memory-program.md",
   "execution_conditions": "Recall cannot be measured without the facts; the ability check is the step that can run now and is a box.",
   "closure_basis": "Closed with basis as an owned trigger; no checkbox and no index next action."
  },
  "M7": {
   "project_objective": "Remaining-step-aware queue ordering.",
   "implementation_ref": "handoffs/active/routing-program.md:L48 @ 5d731fe",
   "gap": "The method pays under queueing at high concurrency.",
   "operational_change": "No task now. Trigger: orchestrator traffic showing sustained queueing beyond the slot count.",
   "benefit_direction": "Avoids port or training work until its deciding evidence exists.",
   "owner": "handoffs/active/routing-program.md",
   "execution_conditions": "At np<=8 decode latency dominates; no queue exists to reorder.",
   "closure_basis": "Closed with basis as an owned trigger; no checkbox and no index next action."
  },
  "M8": {
   "project_objective": "Decayed swap-round expert placement as a replay arm.",
   "implementation_ref": "handoffs/active/deepseek-v41-flash-evaluation.md:L1 @ 5d731fe",
   "gap": "The lane replays its own cache policies on retained traces; the swap-round policy is undocumented beyond its decay constant.",
   "operational_change": "No task now. Trigger: the next expert-cache policy replay being scheduled.",
   "benefit_direction": "Avoids port or training work until its deciding evidence exists.",
   "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
   "execution_conditions": "Adding an arm is only useful inside a replay that is already running.",
   "closure_basis": "Closed with basis as an owned trigger; no checkbox and no index next action."
  },
  "M9": {
   "project_objective": "Hugepage warm-up of the host n-gram table; llm.asm as a compiled reference.",
   "implementation_ref": "handoffs/active/cpu-decode-roofline-program.md:L155,L163 @ 5d731fe",
   "gap": "The hugepage probe closed for model weights; the n-gram table path on Qwen4 is not yet profiled on CPU.",
   "operational_change": "No task now. Trigger: Qwen4 CPU bring-up showing table gather or page faults above 2% of step time; or the byte-exactness test finding a divergence (then compile llm.asm as the reference).",
   "benefit_direction": "Avoids port or training work until its deciding evidence exists.",
   "owner": "handoffs/active/cpu-decode-roofline-program.md",
   "execution_conditions": "Bring-up has to produce the profile first.",
   "closure_basis": "Closed with basis as an owned trigger; no checkbox and no index next action."
  },
  "M10": {
   "project_objective": "KV scorer follow-ups.",
   "implementation_ref": "handoffs/active/long-context-program.md:L207-L212 @ 5d731fe",
   "gap": "KV2 is dense-only; fused signal extraction and a Qwen4 estimator need training or graph changes.",
   "operational_change": "No task now. Trigger: the scorer replay reaching within 3 items of the full cache at keep 0.8 (fused extraction, Qwen4 estimator), or a dense model entering the lineup (KV2 replay).",
   "benefit_direction": "Avoids port or training work until its deciding evidence exists.",
   "owner": "handoffs/active/long-context-program.md",
   "execution_conditions": "The replay box decides whether any of this is worth doing.",
   "closure_basis": "Closed with basis as an owned trigger; no checkbox and no index next action."
  },
  "K1": {
   "project_objective": "Quantization context.",
   "implementation_ref": "handoffs/active/quantization-and-low-bit.md:L272,L297 @ 5d731fe",
   "gap": "No gap that needs work: the finding is a rule or context for existing work.",
   "operational_change": "None; recorded in the entry and cited when the related box runs.",
   "benefit_direction": "Prevents a wrong assumption later.",
   "owner": "handoffs/active/quantization-and-low-bit.md",
   "execution_conditions": "No execution; documentation at Stage 4 through entry dispositions only.",
   "closure_basis": "Closed with basis as knowledge-only: use upstream exllamav3 v1.5.0 or later if an EXL3 quantization is ever run (the off-by-one is fixed there) and do not apply the fast-quant fork; scalar-only search control loses most of the gain in the paper's own ablation; SOAR is a data-free control arm only; H-Scale's diagonal weighting is the same statistic as the imatrix."
  },
  "K2": {
   "project_objective": "AutoKernel context.",
   "implementation_ref": "handoffs/active/autokernel-akx-program.md:L213-L221 @ 5d731fe",
   "gap": "No gap that needs work: the finding is a rule or context for existing work.",
   "operational_change": "None; recorded in the entry and cited when the related box runs.",
   "benefit_direction": "Prevents a wrong assumption later.",
   "owner": "handoffs/active/autokernel-akx-program.md",
   "execution_conditions": "No execution; documentation at Stage 4 through entry dispositions only.",
   "closure_basis": "Closed with basis as knowledge-only: guarded fast path with fallback to the incumbent is a planner seed pattern; a score above the analytical bound is reviewed as an anchor defect, which the existing bound audit already does."
  },
  "K3": {
   "project_objective": "Kernel context.",
   "implementation_ref": "handoffs/active/speculative-decoding.md:L254-L256 @ 5d731fe",
   "gap": "No gap that needs work: the finding is a rule or context for existing work.",
   "operational_change": "None; recorded in the entry and cited when the related box runs.",
   "benefit_direction": "Prevents a wrong assumption later.",
   "owner": "handoffs/active/kernel-champion-and-promotion.md",
   "execution_conditions": "No execution; documentation at Stage 4 through entry dispositions only.",
   "closure_basis": "Closed with basis as knowledge-only: the lane already runs decode inside HIP graphs and Wave 31 covers fused hyper-connections; Perence's remaining claims need hardware features gfx90a lacks or are sizing notes for a later profile."
  },
  "K4": {
   "project_objective": "Model-queue context.",
   "implementation_ref": "handoffs/active/model-evaluation-queue.md:L233-L236 @ 5d731fe",
   "gap": "No gap that needs work: the finding is a rule or context for existing work.",
   "operational_change": "None; recorded in the entry and cited when the related box runs.",
   "benefit_direction": "Prevents a wrong assumption later.",
   "owner": "handoffs/active/model-evaluation-queue.md",
   "execution_conditions": "No execution; documentation at Stage 4 through entry dispositions only.",
   "closure_basis": "Closed with basis as knowledge-only: a per-file, per-device known-answer smoke is the pattern the bring-up box already follows; carry commit 04b24aa5 at the next upstream sync; lane MTP depth-2 acceptance (71.63%) sits inside the range an independent blog reports."
  },
  "K5": {
   "project_objective": "Serving benchmark reporting.",
   "implementation_ref": "handoffs/active/speculative-decoding.md:L263 @ 5d731fe",
   "gap": "No gap that needs work: the finding is a rule or context for existing work.",
   "operational_change": "None; recorded in the entry and cited when the related box runs.",
   "benefit_direction": "Prevents a wrong assumption later.",
   "owner": "handoffs/active/speculative-decoding.md",
   "execution_conditions": "No execution; documentation at Stage 4 through entry dispositions only.",
   "closure_basis": "Closed with basis as knowledge-only: report conversation, structured and prose fixtures separately with acceptance per fixture when Qwen4 serving is benchmarked."
  },
  "K6": {
   "project_objective": "KV compaction arithmetic.",
   "implementation_ref": "handoffs/active/long-context-program.md:L207 @ 5d731fe",
   "gap": "No gap that needs work: the finding is a rule or context for existing work.",
   "operational_change": "None; recorded in the entry and cited when the related box runs.",
   "benefit_direction": "Prevents a wrong assumption later.",
   "owner": "handoffs/active/long-context-program.md",
   "execution_conditions": "No execution; documentation at Stage 4 through entry dispositions only.",
   "closure_basis": "Closed with basis as knowledge-only: KV2 evicts by masking and never shrinks the cache, so its budgets are not bytes saved."
  },
  "P15": {
   "project_objective": "Whether epyc-root builds harness adapters in-house, and on what loop, before any Qwen4 RL.",
   "implementation_ref": "epyc-inference-research:scripts/benchmark/, epyc-orchestrator:src/; epyc-inference-research:scripts/benchmark/, epyc-orchestrator:src/ (harness rollout logging); epyc-inference-research:scripts/benchmark/harness_adapter_merge_eval.py",
   "gap": "Audit the published harness-adapter artifacts before any adopt decision: from the HF file listings record size, sha256, base model and LoRA config for the Inkling-2-Mini pi/Hermes/Codex `-GGUF` repos (merged Q8_0 + F16 L / Preflight the local harness-adapter pilot on our stack before any RL step: (a) a <=2B model (LFM3-1.7B class) loads on an experimental llama.cpp CPU build and in an isolated ROCm PyTorch + PEFT venv on the MI210 (no FP8) / Run the local harness-adapter pilot as a synchronous GRPO loop (not TRL AsyncGRPO, which is vLLM-only): <=2B model on the orchestrator harness, 30 admissible training tasks screened to drop base pass-rate 0 or 1, groups ",
   "operational_change": "Add boxes HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1, HARNESS-ADAPTER-PILOT-PREFLIGHT-1, HARNESS-ADAPTER-LOCAL-PILOT-1 to handoffs/active/harness-program.md; plus HARNESS-ADAPTER-QWEN4-OWN-RL-EXPLORE-1 (operator decision D4)",
   "benefit_direction": "No-go for Qwen4 own-harness RL unless the pilot clears the approved go rule AND the projected 120-step Qwen4 run is under 2 weeks",
   "owner": "handoffs/active/harness-program.md",
   "execution_conditions": "Implementation and isolated probes are permitted now on experimental branches, isolated venvs and scratch; nothing touches the frozen v11 kernel store or the live stack; production activation of any result needs its own promotion/approval path. Holds respected: op-ak-hold and dispatch holds are launch-only, so boxes are allowed.",
   "closure_basis": "Immediate bounded work retained as P15; broader reproduction stays trigger-gated."
  },
  "P16": {
   "project_objective": "How the kernel dashboard shows launch-count/fusion levers without inventing gap or prologue bars.",
   "implementation_ref": "epyc-inference-research:data/ (retained-raw traces + receipt); epyc-root:data/serving_scoreboard.json, epyc-root:dashboard/static/amd-ai-lab/app.js, epyc-root:scripts/dashboard/export_amd_ai_lab.py; epyc-root:data/serving_scoreboard.json, epyc-root:scripts/dashboard/export_amd_ai_lab.py, epyc-root:scripts/dashboard/tests/",
   "gap": "Fix the AMD AI Lab exporter drift before adding any lever field: `data/serving_scoreboard.json` holds 8 levers / 6 eras while the hand-mirrored `dashboard/static/amd-ai-lab/data/catalog.json` holds 28 / 12, so running `s / Preserve the per-dispatch rocprofv3 traces behind launch-count lever rows before scratch cleanup deletes them: compress and sha256 the before/after `kernel_trace.csv` pairs (the 89 under `/mnt/raid0/llm/tmp/s1-q4-fuse/`  / Add an optional `levers[].chain_timeline` (schema `amd-ai-lab.chain_timeline.v1`: unit us, window decode_token or moe_block, before/after commit, launches, span_us, kernels with start_us and dur_us, saved_us, n_windows) ",
   "operational_change": "Add boxes AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1, AMD-AI-LAB-TRACE-RECEIPTS-1, AMD-AI-LAB-CHAIN-TIMELINE-1 to handoffs/active/engineering-hygiene-backlog.md",
   "benefit_direction": "Promote the strip only for lever rows with a preserved before/after trace pair",
   "owner": "handoffs/active/engineering-hygiene-backlog.md",
   "execution_conditions": "Implementation and isolated probes are permitted now on experimental branches, isolated venvs and scratch; nothing touches the frozen v11 kernel store or the live stack; production activation of any result needs its own promotion/approval path. Holds respected: op-ak-hold and dispatch holds are launch-only, so boxes are allowed.",
   "closure_basis": "Immediate bounded work retained as P16; broader reproduction stays trigger-gated."
  },
  "P17": {
   "project_objective": "Whether the anchor gate can be run on the full index without corrupting it.",
   "implementation_ref": "epyc-root:.claude/skills/research-intake/scripts/validate_intake.py::write_anchor_marks, epyc-root:.claude/skills/research-intake/scripts/tests/test_anchor_gates.py",
   "gap": "Fix `write_anchor_marks` in `.claude/skills/research-intake/scripts/validate_intake.py` (L847-874): when the line after `quote_sha256` is a block-style `anchor_mark:` it deletes only that line and leaves the three child ",
   "operational_change": "Add boxes INTAKE-ANCHOR-MARK-ORPHAN-FIX-1 to handoffs/active/engineering-hygiene-backlog.md",
   "benefit_direction": "Done when the test and a full-index copy run pass",
   "owner": "handoffs/active/engineering-hygiene-backlog.md",
   "execution_conditions": "Implementation and isolated probes are permitted now on experimental branches, isolated venvs and scratch; nothing touches the frozen v11 kernel store or the live stack; production activation of any result needs its own promotion/approval path. Holds respected: op-ak-hold and dispatch holds are launch-only, so boxes are allowed.",
   "closure_basis": "Immediate bounded work retained as P17; broader reproduction stays trigger-gated."
  },
  "P18": {
   "project_objective": "What a bit-exact receipt can mean on Zen 5 (thread count) and on gfx90a (MFMA rounding/flush), and which gates are meaningful.",
   "implementation_ref": "epyc-inference-research:scripts/autokernel/ (isolated venv runner); epyc-llama:ggml/src/ggml-cpu/ops.cpp (experimental branch); epyc-llama:ggml/src/ggml-cpu/ops.cpp (experimental branch), epyc-inference-research:scripts/benchmark/; epyc-llama:ggml/src/ggml-cuda/fattn-gqa-verify.cu (read-only), epyc-inference-research:scripts/benchmark/; epyc-llama:tests/test-backend-ops.cpp (experimental branch), epyc-inference-research:scripts/autokernel/",
   "gap": "Build and run a full-logit hash determinism probe on an experimental CPU build (never the frozen v11 store), in the shape of Vosti's harness: >=20 seeded token-id prompts with kv below and at/above 512, greedy, sha256 of / If the determinism probe confirms nth-dependent bytes, prototype an nth-independent CPU flash-attention split-KV on an experimental branch: a fixed chunk count (for example 192, divisible by 24/48/96) or fixed chunk leng / Extend the AK keep gate around `AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1` (L49) with: a numeric-class column per touched HIP op leg (INT-EXACT bit-exact vs CPU; FMA-CHAIN bit-exact only vs matched-order reference; FTZ-M / Read, then run, MMA-Sim's CDNA2 equivalence test on the MI210 in an isolated venv (ROCm PyTorch >=2.9, ninja, mmasim 2.1.2, mmasim-kernels; MIT): `tests/equivalence/test_amd_cdna2.py` with trials raised to about 10,000 p / Probe the suspected softmax-tail flush bias in the default v11 HIP verify attention (fattn-gqa-verify RF7, PREC=0 stores p as fp16 for the P*V MFMA while the row sum adds fp32 p; `fattn-gqa-verify.cu:L250-252, L305 @ 32a",
   "operational_change": "Add boxes CPU-LOGIT-HASH-DETERMINISM-PROBE-1, CPU-FA-SPLITKV-NTH-INVARIANT-1, AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1, MMASIM-CDNA2-MI210-EQUIV-1, FA-VERIFY-P-TAIL-FTZ-PROBE-1 to handoffs/active/autokernel-akx-program.md, handoffs/active/cpu-decode-roofline-program.md, handoffs/active/kernel-champion-and-promotion.md",
   "benefit_direction": "Split-KV prototype only if the probe confirms nth-dependence; FTZ probe stops at gate 1 below 1e-6",
   "owner": "handoffs/active/cpu-decode-roofline-program.md",
   "execution_conditions": "Implementation and isolated probes are permitted now on experimental branches, isolated venvs and scratch; nothing touches the frozen v11 kernel store or the live stack; production activation of any result needs its own promotion/approval path. Holds respected: op-ak-hold and dispatch holds are launch-only, so boxes are allowed.",
   "closure_basis": "Immediate bounded work retained as P18; broader reproduction stays trigger-gated."
  },
  "P19": {
   "project_objective": "Which dive-verified decode levers enter the Qwen4 MI210/CPU and MoE lanes, each behind its own cheap gate.",
   "implementation_ref": "epyc-llama:ggml/src/ggml-cpu/ (experimental branch), epyc-inference-research:scripts/benchmark/; epyc-llama:ggml/src/ggml-cuda/ (experimental branch), epyc-inference-research:scripts/kernel_rnd/; epyc-llama:src/models/qwen4exp.cpp (experimental Qwen4 branch); epyc-llama:tools/server/server-context.cpp (read-only), epyc-inference-research:scripts/benchmark/",
   "gap": "Forward-port llama.cpp PR #33702 (merge `a105b1924`; the MTP eh_proj input becomes one 2D matmul in `src/models/qwen4exp.cpp`, model-graph code only) as one commit onto the experimental Qwen4 branch, which v11, v12-unifi / Time the served verify sampler, which runs on the CPU in llama-server v11 (`server-context.cpp:2877`; only the draft top-k(10) is offloaded, `speculative.cpp:905-912 @ 32a68f07a`): full CPU sampler step at verify batch n / Size the gfx90a substitute for PDL on the Qwen4 hyper-connection chain (combine+norm, down+SiLU, up+gate mix, router GEMM): microbenchmark a two-kernel dependent chain vs the fused kernel under HIP-graph replay to get th / Run the offline CPU-only top-r expert-correction KLD probe on Qwen3.6-35B-A3B (no MI210 grant): base arm = a Q2-class routed-expert copy, high arm = Q4_K_M and Q8_0, masked so the router's top-r experts (r=0,1,2,3, plus ",
   "operational_change": "Add boxes QWEN4-MTP-EHPROJ-PR33702-PORT-1, SPEC-VERIFY-CPU-SAMPLER-TIMING-1, QWEN4-HC-CHAIN-FUSION-SIZING-1, MOE-TOPR-CORRECTION-KLD-PROBE-1 to handoffs/active/cpu-decode-roofline-program.md, handoffs/active/kernel-champion-and-promotion.md, handoffs/active/model-evaluation-queue.md, handoffs/active/speculative-decoding.md",
   "benefit_direction": "Each item has its own first-gate stop (sampler <1% of step, boundary cost <1 us, KLD futility look)",
   "owner": "handoffs/active/model-evaluation-queue.md",
   "execution_conditions": "Implementation and isolated probes are permitted now on experimental branches, isolated venvs and scratch; nothing touches the frozen v11 kernel store or the live stack; production activation of any result needs its own promotion/approval path. Holds respected: op-ak-hold and dispatch holds are launch-only, so boxes are allowed.",
   "closure_basis": "Immediate bounded work retained as P19; broader reproduction stays trigger-gated."
  },
  "M11": {
   "project_objective": "Harness-adapter ecosystem triggers (Qwen4 adapter evals, async sync contract, allocation, full-weight sync)",
   "implementation_ref": "Dive-verified sources: intake-3521, intake-3551, intake-3552, intake-3563, intake-3568, intake-3569",
   "gap": "Every row depends on an external release or on the pilot result; nothing useful can run before either.",
   "operational_change": "None now; Reopen when harness-hub publishes Qwen4 adapter checkpoints with evals (then extend the merge-eval path), or when HARNESS-ADAPTER-LOCAL-PILOT-1 passes its go rule (then build the file-based adapter-sync shim or an Atropos-style loop), or when a full-weight RL run is proposed.",
   "benefit_direction": "Avoids building ahead of a deciding result or release.",
   "owner": "handoffs/active/harness-program.md",
   "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
   "closure_basis": "Every row depends on an external release or on the pilot result; nothing useful can run before either."
  },
  "M12": {
   "project_objective": "MoE hybrid MI210+EPYC expert-correction follow-ons",
   "implementation_ref": "Dive-verified sources: intake-3515, intake-3543",
   "gap": "Qwen3.6/Qwen4-35B-A3B already fit the MI210 at Q8_0 and DS41F has no resident low-bit base that fits; the GPU hand-off work is only worth building if the CPU-only KLD probe shows the correction recovers quality.",
   "operational_change": "None now; Reopen only if MOE-TOPR-CORRECTION-KLD-PROBE-1 reaches its stop-on-answer (r=3 KLD <= 0.4x r=0).",
   "benefit_direction": "Avoids building ahead of a deciding result or release.",
   "owner": "handoffs/active/cpu-decode-roofline-program.md",
   "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
   "closure_basis": "Qwen3.6/Qwen4-35B-A3B already fit the MI210 at Q8_0 and DS41F has no resident low-bit base that fits; the GPU hand-off work is only worth building if the CPU-only KLD probe shows the correction recovers quality."
  },
  "M13": {
   "project_objective": "Attention routing / head-importance probes for KV compaction (Ark, retrieval-aware distillation, G&A heads)",
   "implementation_ref": "Dive-verified sources: intake-3530, intake-3557, intake-3565",
   "gap": "Ark is trained from scratch with no conversion experiment and its repo is empty; head-ablation priors only matter once the existing Expected Attention screen says scoring helps.",
   "operational_change": "None now; Reopen when EA-POOL-SCREEN files a 'scoring' verdict (then one learned or head-ablation prior arm), or when goombalab/ark publishes kernel code (then read the decode kernels once).",
   "benefit_direction": "Avoids building ahead of a deciding result or release.",
   "owner": "handoffs/active/long-context-program.md",
   "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
   "closure_basis": "Ark is trained from scratch with no conversion experiment and its repo is empty; head-ablation priors only matter once the existing Expected Attention screen says scoring helps."
  },
  "M14": {
   "project_objective": "Kernel launch and verifier-tooling triggers (GPU exact sampler, cooperative launch, ROCm upgrade, AMDGCN checkers, VNNI follow-up)",
   "implementation_ref": "Dive-verified sources: intake-3517, intake-3548, intake-3554, intake-3559, intake-3567",
   "gap": "Each row is conditional on a measurement in P19 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today.",
   "operational_change": "None now; Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.",
   "benefit_direction": "Avoids building ahead of a deciding result or release.",
   "owner": "handoffs/active/kernel-champion-and-promotion.md",
   "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
   "closure_basis": "Each row is conditional on a measurement in P19 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today."
  },
  "M15": {
   "project_objective": "Experiential-memory credit assignment (NoteTaker advantage replay, Notes to Self)",
   "implementation_ref": "Dive-verified sources: intake-3526, intake-3540, intake-3556",
   "gap": "NoteTaker's gains need a trained per-benchmark notebook model; only the advantage logic is reusable, and no memory consumer currently assigns credit across tasks.",
   "operational_change": "None now; Reopen when memory-program starts a MemRL credit-assignment design over episodic logs (then replay NoteTaker's suffix-return advantage offline on existing logs).",
   "benefit_direction": "Avoids building ahead of a deciding result or release.",
   "owner": "handoffs/active/memory-program.md",
   "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
   "closure_basis": "NoteTaker's gains need a trained per-benchmark notebook model; only the advantage logic is reusable, and no memory consumer currently assigns credit across tasks."
  },
  "M16": {
   "project_objective": "Qwen4 PLE host prefetch and Fujitsu PHOTON watch",
   "implementation_ref": "Dive-verified sources: intake-3513, intake-3555",
   "gap": "Qwen4 Q8_0 peaks at 37.09 GiB on the MI210, so all-HBM PLE is the first fix; the PHOTON press release is unreachable (HTTP 429) and only a July critique is verified.",
   "operational_change": "None now; Reopen PLE host prefetch only if the all-HBM PLE ablation in QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 shows the PLE table must stay on the host; reopen PHOTON when the December release or a paper is fetchable.",
   "benefit_direction": "Avoids building ahead of a deciding result or release.",
   "owner": "handoffs/active/model-evaluation-queue.md",
   "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
   "closure_basis": "Qwen4 Q8_0 peaks at 37.09 GiB on the MI210, so all-HBM PLE is the first fix; the PHOTON press release is unreachable (HTTP 429) and only a July critique is verified."
  },
  "M17": {
   "project_objective": "Code-judge selection probe (filter before judging)",
   "implementation_ref": "Dive-verified sources: intake-3527",
   "gap": "The verified gain holds only on public-pass subsets and the paper's own prospective joint test failed; no current EPYC selection path uses an LLM judge over unfiltered pools.",
   "operational_change": "None now; Reopen when an EV lane or AutoPilot selection adopts an LLM judge over candidate pools (then run the public-filter vs judge headroom probe on an existing best-of-N pool).",
   "benefit_direction": "Avoids building ahead of a deciding result or release.",
   "owner": "handoffs/active/eval-tower-program.md",
   "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
   "closure_basis": "The verified gain holds only on public-pass subsets and the paper's own prospective joint test failed; no current EPYC selection path uses an LLM judge over unfiltered pools."
  },
  "M18": {
   "project_objective": "Constellation closed-form audio bridge probe",
   "implementation_ref": "Dive-verified sources: intake-3533",
   "gap": "The verified result is 100-way latent retrieval with n=100 and one seed, not generation; INF-79 Phase 0 has not started build work.",
   "operational_change": "None now; Reopen when the multimodal-pipeline track schedules an audio-understanding probe for a text-only local model (then the CPU ridge R@5 probe with 3 seeds and a shuffled control).",
   "benefit_direction": "Avoids building ahead of a deciding result or release.",
   "owner": "handoffs/active/speech-and-multimodal.md",
   "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
   "closure_basis": "The verified result is 100-way latent retrieval with n=100 and one seed, not generation; INF-79 Phase 0 has not started build work."
  },
  "K7": {
   "project_objective": "Harness/RL knowledge records (adapter cost anchors, trainer decision, drift logging, bottleneck diagnostics, RL determinism cost)",
   "implementation_ref": "Dive-verified sources: intake-3513, intake-3521, intake-3537, intake-3551, intake-3568",
   "gap": "Recorded as the verified basis for the note-12 answer; the operational work is carried by P15.",
   "operational_change": "None; knowledge-only record at the owner.",
   "benefit_direction": "Prevents re-deriving settled answers.",
   "owner": "handoffs/active/harness-program.md",
   "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
   "closure_basis": "Recorded as the verified basis for the note-12 answer; the operational work is carried by P15."
  },
  "K8": {
   "project_objective": "Kernel/numerics knowledge records (PDL answer, MFMA rounding classes, MIOpen flags, i8 legs, A5 dot, ea7512b, IQ2 LDS cost)",
   "implementation_ref": "Dive-verified sources: intake-3515, intake-3516, intake-3517, intake-3549, intake-3567, intake-3571, intake-3573",
   "gap": "Settled answers or no-port findings; they inform P16/P18/P19 and need no separate work.",
   "operational_change": "None; knowledge-only record at the owner.",
   "benefit_direction": "Prevents re-deriving settled answers.",
   "owner": "handoffs/active/kernel-champion-and-promotion.md",
   "execution_conditions": "No execution; durable trigger prose or knowledge note only, no checkbox.",
   "closure_basis": "Settled answers or no-port findings; they inform P16/P18/P19 and need no separate work."
  },
  "K9": {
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
 "opportunity_scan": [
  {
   "scan_id": "S1",
   "source_ref": "intake-3574 dive d01",
   "implementation_ref": "handoffs/active/quantization-and-low-bit.md:L25,L100-L108; handoffs/completed/rocm-kernel-authoring.md:L353 @ 5d731fe; upstream ggml-cuda/mmvq.cu at fda623ac (read in dive d01)",
   "mechanism": "Per-type MMVQ/MMQ verify-width crossover on gfx90a",
   "consumer": "handoffs/active/kernel-champion-and-promotion.md",
   "application": "One forced-route sweep per type and width, then an end-to-end verify check and a KLD re-gate for flipped routes.",
   "disposition": "actionable",
   "ledger_ids": [
    "D6-3574-00"
   ],
   "basis": "Source passages and the current handoff state were read; the missing behavior is in the gap field of the packet review."
  },
  {
   "scan_id": "S2",
   "source_ref": "intake-3581 dive d06; intake-3602 dive d13; intake-3613 dive w2d",
   "implementation_ref": "progress/2026-12/2026-12-05-s1.md:L46,L71-L79; handoffs/active/speculative-decoding.md:L251-L257 @ 5d731fe",
   "mechanism": "HIP graph reuse across slot-count changes: tail probe, then keyed-cache design",
   "consumer": "handoffs/active/kernel-champion-and-promotion.md",
   "application": "Count and time first (tail probe); write a keyed-cache design only if the tail is at least 5% of wall time.",
   "disposition": "actionable",
   "ledger_ids": [
    "D6-3581-00",
    "D6-3602-01",
    "D6-3613-01"
   ],
   "basis": "Source passages and the current handoff state were read; the missing behavior is in the gap field of the packet review."
  },
  {
   "scan_id": "S3",
   "source_ref": "intake-3602 dive d13; intake-3613 dive w2d",
   "implementation_ref": "handoffs/active/speculative-decoding.md:L100-L101,L263-L265,L383-L386; progress/2026-12/2026-12-05-s1.md:L71-L79 @ 5d731fe",
   "mechanism": "Speculation on/off curve against np",
   "consumer": "handoffs/active/speculative-decoding.md",
   "application": "One ABBA on/off curve over np per model, ending in a one-line rule.",
   "disposition": "actionable",
   "ledger_ids": [
    "D6-3602-00",
    "D6-3613-00"
   ],
   "basis": "Source passages and the current handoff state were read; the missing behavior is in the gap field of the packet review."
  },
  {
   "scan_id": "S4",
   "source_ref": "intake-3575 dive d02; intake-3603 dive d14; intake-3605 dive w2a",
   "implementation_ref": "handoffs/active/CURRENT-CAMPAIGN.md:L31; handoffs/active/long-context-program.md:L94 @ 5d731fe; vLLM PR 59774 at 678cc6e (read in dives d02, w2a)",
   "mechanism": "KV cost share receipt and offline Octave quality check",
   "consumer": "handoffs/active/kv-cache-program.md",
   "application": "A share receipt from existing traces, then an offline CPU quality check with the PR's reference quantizer.",
   "disposition": "actionable",
   "ledger_ids": [
    "D6-3575-00",
    "D6-3575-01",
    "D6-3603-00",
    "D6-3605-00",
    "D6-3605-01"
   ],
   "basis": "Source passages and the current handoff state were read; the missing behavior is in the gap field of the packet review."
  },
  {
   "scan_id": "S5",
   "source_ref": "intake-3576 dive d03; intake-3577 dive d03",
   "implementation_ref": "handoffs/active/quantization-and-low-bit.md:L80,L272 @ 5d731fe",
   "mechanism": "SAGE-EXL3 mixed-K fixture from public pack headers",
   "consumer": "handoffs/active/quantization-and-low-bit.md",
   "application": "Header-only read of two public packs into a fixture and a histogram.",
   "disposition": "actionable",
   "ledger_ids": [
    "D6-3576-00",
    "D6-3577-00"
   ],
   "basis": "Source passages and the current handoff state were read; the missing behavior is in the gap field of the packet review."
  },
  {
   "scan_id": "S6",
   "source_ref": "intake-3589 dive d09; intake-3590 dive d09; intake-3607 dive w2b; intake-3621 dive w3c",
   "implementation_ref": "handoffs/active/quantization-and-low-bit.md:L264,L287,L297-L300 @ 5d731fe; llama.cpp ggml-quants.c at 4f96610ea3b7 (read in dive w3c)",
   "mechanism": "GGUF recipe search: layer-error proxy and one-tensor Hessian scale refit",
   "consumer": "handoffs/active/quantization-and-low-bit.md",
   "application": "A layer-error proxy checked against KLD on the first 20 candidates, and a one-tensor same-bytes refit probe.",
   "disposition": "actionable",
   "ledger_ids": [
    "D6-3589-00",
    "D6-3590-00",
    "D6-3607-00",
    "D6-3621-00"
   ],
   "basis": "Source passages and the current handoff state were read; the missing behavior is in the gap field of the packet review."
  },
  {
   "scan_id": "S7",
   "source_ref": "intake-3580 dive d05",
   "implementation_ref": "handoffs/active/cpu-decode-roofline-program.md:L163 @ 5d731fe; llm.asm at f9e1d34 (read in dive d05)",
   "mechanism": "CPU Q8_0 batch- and thread-invariance byte test",
   "consumer": "handoffs/active/cpu-decode-roofline-program.md",
   "application": "One test with a scalar fixed-order reference and a batch x thread byte-compare sweep.",
   "disposition": "actionable",
   "ledger_ids": [
    "D6-3580-00"
   ],
   "basis": "Source passages and the current handoff state were read; the missing behavior is in the gap field of the packet review."
  },
  {
   "scan_id": "S8",
   "source_ref": "intake-3583 dive d07; intake-3593 dive d10",
   "implementation_ref": "handoffs/active/speculative-decoding.md:L30 @ 5d731fe; upstream commit 04b24aa5 (read in dive d10)",
   "mechanism": "MTP draft head: lm_head share, then context rows for the 32k sub-head",
   "consumer": "handoffs/active/speculative-decoding.md",
   "application": "Measure the lm_head share first; if it can pay, add context rows and re-run the failing d32k cell.",
   "disposition": "actionable",
   "ledger_ids": [
    "D6-3583-00",
    "D6-3593-00"
   ],
   "basis": "Source passages and the current handoff state were read; the missing behavior is in the gap field of the packet review."
  },
  {
   "scan_id": "S9",
   "source_ref": "intake-3592 dive d10",
   "implementation_ref": "handoffs/active/speculative-decoding.md:L30,L263; handoffs/active/model-evaluation-queue.md:L233-L236,L362; progress/2026-12/2026-12-05-s2.md:L3-L12 @ 5d731fe; upstream commit 0a069810 (read in dive d10)",
   "mechanism": "Qwen4 MTP hidden-norm fix: presence check and paired acceptance A/B",
   "consumer": "handoffs/active/model-evaluation-queue.md",
   "application": "Presence check, shape dump, then a paired 40-prompt acceptance A/B per model with an old-binary fallback.",
   "disposition": "actionable",
   "ledger_ids": [
    "D6-3592-00",
    "D6-3592-01",
    "D6-3592-02"
   ],
   "basis": "Source passages and the current handoff state were read; the missing behavior is in the gap field of the packet review."
  },
  {
   "scan_id": "S10",
   "source_ref": "intake-3575 dive d02; intake-3585 dive d08; intake-3591 dive d08; intake-3608 dive w2c; intake-3609 dive w2c; intake-3615 dive w3a; intake-3624 dive w3d; intake-3625 dive w4a; intake-3626 dive w4a",
   "implementation_ref": "handoffs/active/autokernel-akx-program.md:L31,L49-L52,L148,L213-L229; handoffs/active/autokernel-loop.md:L223-L224; handoffs/active/holds.yaml (op-ak-hold, launch_only) @ 5d731fe",
   "mechanism": "AutoKernel keep-gate hardening against reward hacking and weak oracles",
   "consumer": "handoffs/active/autokernel-akx-program.md",
   "application": "Eight boxes on the retained standalone gate library: five offline tooling boxes and three targeted device runs.",
   "disposition": "actionable",
   "ledger_ids": [
    "D6-3575-03",
    "D6-3585-00",
    "D6-3585-01",
    "D6-3591-00",
    "D6-3591-01",
    "D6-3591-02",
    "D6-3591-04",
    "D6-3608-00",
    "D6-3609-00",
    "D6-3615-00",
    "D6-3615-01",
    "D6-3624-00",
    "D6-3625-00",
    "D6-3626-00",
    "D6-3626-01"
   ],
   "basis": "Source passages and the current handoff state were read; the missing behavior is in the gap field of the packet review."
  },
  {
   "scan_id": "S11",
   "source_ref": "intake-3594 dive d11; intake-3596 dive d11",
   "implementation_ref": "handoffs/active/eval-tower-program.md:L331; handoffs/active/speculative-decoding.md:L259 @ 5d731fe",
   "mechanism": "Test-time-compute adoption receipt",
   "consumer": "handoffs/active/eval-tower-program.md",
   "application": "A receipt rule, a required-n calculator and one worked example on public traces.",
   "disposition": "actionable",
   "ledger_ids": [
    "D6-3594-00",
    "D6-3596-00"
   ],
   "basis": "Source passages and the current handoff state were read; the missing behavior is in the gap field of the packet review."
  },
  {
   "scan_id": "S12",
   "source_ref": "intake-3599 dive d12; intake-3600 dive d12; intake-3611 dive w2e; intake-3622 dive w3d",
   "implementation_ref": "handoffs/active/autopilot-program.md:L509; handoffs/active/eval-tower-program.md:L29; handoffs/active/harness-program.md:L81; handoffs/active/model-evaluation-queue.md:L233 @ 5d731fe",
   "mechanism": "Qwen4 slot sampler and harness-property A/B",
   "consumer": "handoffs/active/harness-program.md",
   "application": "A six-arm paired sampler A/B with a hang-rate screen, and three single-property harness arms on the existing client spike.",
   "disposition": "actionable",
   "ledger_ids": [
    "D6-3599-00",
    "D6-3600-00",
    "D6-3611-00",
    "D6-3622-00",
    "D6-3622-01"
   ],
   "basis": "Source passages and the current handoff state were read; the missing behavior is in the gap field of the packet review."
  },
  {
   "scan_id": "S13",
   "source_ref": "intake-3614 dive w2d; intake-3617 dive w3b; intake-3618 dive w3b",
   "implementation_ref": "handoffs/active/long-context-program.md:L207-L212 @ 5d731fe; GateSight repo at 328b5e31ebed and KVsquared at 1d7d5bd (read in dives w2d, w3b)",
   "mechanism": "Recurrent-aware KV scorer replay on the hybrid 27B",
   "consumer": "handoffs/active/long-context-program.md",
   "application": "A scorer-overlap stage on CPU, a KL screen, then keep-list injection on the 60-item harness with three arms.",
   "disposition": "actionable",
   "ledger_ids": [
    "D6-3614-00",
    "D6-3617-00",
    "D6-3618-00"
   ],
   "basis": "Source passages and the current handoff state were read; the missing behavior is in the gap field of the packet review."
  },
  {
   "scan_id": "S14",
   "source_ref": "intake-3598 dive d12; intake-3623 dive w3d",
   "implementation_ref": "handoffs/active/model-evaluation-queue.md:L236 @ 5d731fe; Mubit patch files (read in dive d12)",
   "mechanism": "Qwen4 n-gram table patch overlay: general-ability check",
   "consumer": "handoffs/active/memory-program.md",
   "application": "A lookup-time overlay plus a paired general-ability check; recall is not measured because the facts are not public.",
   "disposition": "actionable",
   "ledger_ids": [
    "D6-3598-00",
    "D6-3623-00"
   ],
   "basis": "Source passages and the current handoff state were read; the missing behavior is in the gap field of the packet review."
  },
  {
   "scan_id": "S15",
   "source_ref": "intake-3575 dive d02; intake-3584 dive d07; intake-3605 dive w2a",
   "implementation_ref": "handoffs/active/CURRENT-CAMPAIGN.md:L31 @ 5d731fe; vLLM PR 59774 at 678cc6e",
   "mechanism": "Octave KV port to gfx90a and Zen 5; multi-slot row-invariance check",
   "consumer": "handoffs/active/kv-cache-program.md",
   "application": "No task now. Trigger: the offline quality check passes at fewer bytes and the share receipt shows attention at or above 15% of step time at d128k, or a served context no longer fits in 64 GB; the row-invariance check is triggered by any multi-slot output mismatch report.",
   "disposition": "context-only",
   "ledger_ids": [
    "D6-3575-02",
    "D6-3575-04",
    "D6-3584-02",
    "D6-3605-02"
   ],
   "basis": "The immediate useful step is the measurement pair in the kv packet; a port before those numbers would be built on random-data quality only."
  },
  {
   "scan_id": "S16",
   "source_ref": "intake-3576 dive d03; intake-3578 dive d03; intake-3579 dive d04; intake-3590 dive d09; intake-3610 dive w2b",
   "implementation_ref": "handoffs/active/quantization-and-low-bit.md:L264,L272,L287 @ 5d731fe",
   "mechanism": "EXL3 quantizer port, SAGE KLD re-measure, FP4 scale-search and proxy-search follow-ups",
   "consumer": "handoffs/active/quantization-and-low-bit.md",
   "application": "No task now. Trigger: a decision to quantize Qwen4 to EXL3 in-house (quantizer port), a same-corpus BF16 reference for the SAGE packs (KLD), the one-tensor refit clearing 3% (scale-search methods), or 20 scored recipe candidates existing (proxy search).",
   "disposition": "context-only",
   "ledger_ids": [
    "D6-3576-01",
    "D6-3578-01",
    "D6-3579-01",
    "D6-3590-01",
    "D6-3610-00"
   ],
   "basis": "The cheap deciding steps are already boxes in the recipe packet and the fixture packet; the rest has no consumer until one of those triggers fires. The quantizer port is not blocked by upstream: it is unfunded until the lane needs its own EXL3 quant."
  },
  {
   "scan_id": "S17",
   "source_ref": "intake-3578 dive d03; intake-3581 dive d06; intake-3583 dive d07; intake-3593 dive d10; intake-3597 dive d11; intake-3603 dive d14; intake-3604 dive d14",
   "implementation_ref": "handoffs/active/speculative-decoding.md:L254-L259,L263 @ 5d731fe",
   "mechanism": "Drafter and loop follow-ups: looped port, drafter precision, copy-draft diagnostic, Spancast, DStreamer recipe, d2t producer",
   "consumer": "handoffs/active/speculative-decoding.md",
   "application": "No task now. Trigger: a paired large-n result meeting the adoption receipt (loop port); the lm_head or draft-step share receipt showing the drafter above 10% of step time (precision A/B); the context-rows A/B passing (copy-draft diagnostic); agent prompts under 2k tokens becoming a served workload (Spancast); a funded DFlash2 retrain (acceptance-aligned recipe); a Qwen MTP checkpoint with a trimmed head appearing (d2t producer).",
   "disposition": "context-only",
   "ledger_ids": [
    "D6-3578-00",
    "D6-3581-01",
    "D6-3583-01",
    "D6-3593-01",
    "D6-3597-00",
    "D6-3603-01",
    "D6-3604-00"
   ],
   "basis": "Each item's deciding measurement is already a box in another packet or depends on an external artifact; none is blocked only by upstream inaction."
  },
  {
   "scan_id": "S18",
   "source_ref": "intake-3591 dive d08; intake-3616 dive w3a",
   "implementation_ref": "handoffs/active/autokernel-akx-program.md:L31,L387-L388 @ 5d731fe",
   "mechanism": "AutoKernel scoring compute term and declared-versus-observed profile signature",
   "consumer": "handoffs/active/autokernel-akx-program.md",
   "application": "No task now. Trigger: the score being used to rank prefill GEMM candidates, or autonomous search resuming.",
   "disposition": "context-only",
   "ledger_ids": [
    "D6-3591-03",
    "D6-3616-00"
   ],
   "basis": "Search loops are retired, so no keep is produced that these fields could change; the hardening boxes cover what protects today's manual A/Bs."
  },
  {
   "scan_id": "S19",
   "source_ref": "intake-3599 dive d12",
   "implementation_ref": "handoffs/active/harness-program.md:L81 @ 5d731fe",
   "mechanism": "Harness board re-runs and sampler disclosures",
   "consumer": "handoffs/active/harness-program.md",
   "application": "No task now. Trigger: a new board release with Qwen4 re-runs or per-harness sampler disclosures.",
   "disposition": "context-only",
   "ledger_ids": [
    "D6-3599-01"
   ],
   "basis": "Our own A/B is the immediate step; the board is context."
  },
  {
   "scan_id": "S20",
   "source_ref": "intake-3598 dive d12; intake-3627 dive w4a",
   "implementation_ref": "handoffs/active/model-evaluation-queue.md:L236 @ 5d731fe",
   "mechanism": "Mubit fact set, table-only patch and recall check with same-relation controls",
   "consumer": "handoffs/active/memory-program.md",
   "application": "No task now. Trigger: the authors releasing the fact set, or the overlay probe passing its ability check; the recall check must then score full answers, at least two unseen paraphrases per fact and a same-relation control set.",
   "disposition": "context-only",
   "ledger_ids": [
    "D6-3598-01",
    "D6-3627-00"
   ],
   "basis": "Recall cannot be measured without the facts; the ability check is the step that can run now and is a box."
  },
  {
   "scan_id": "S21",
   "source_ref": "intake-3602 dive d13",
   "implementation_ref": "handoffs/active/routing-program.md:L48 @ 5d731fe",
   "mechanism": "Remaining-step-aware queue ordering",
   "consumer": "handoffs/active/routing-program.md",
   "application": "No task now. Trigger: orchestrator traffic showing sustained queueing beyond the slot count.",
   "disposition": "context-only",
   "ledger_ids": [
    "D6-3602-02"
   ],
   "basis": "At np<=8 decode latency dominates; no queue exists to reorder."
  },
  {
   "scan_id": "S22",
   "source_ref": "intake-3584 dive d07",
   "implementation_ref": "handoffs/active/deepseek-v41-flash-evaluation.md:L1 @ 5d731fe",
   "mechanism": "Decayed swap-round expert placement as a replay arm",
   "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md",
   "application": "No task now. Trigger: the next expert-cache policy replay being scheduled.",
   "disposition": "context-only",
   "ledger_ids": [
    "D6-3584-01"
   ],
   "basis": "Adding an arm is only useful inside a replay that is already running."
  },
  {
   "scan_id": "S23",
   "source_ref": "intake-3580 dive d05; intake-3581 dive d06; intake-3582 dive d06",
   "implementation_ref": "handoffs/active/cpu-decode-roofline-program.md:L155,L163 @ 5d731fe",
   "mechanism": "Hugepage warm-up of the host n-gram table; llm.asm compile as reference",
   "consumer": "handoffs/active/cpu-decode-roofline-program.md",
   "application": "No task now. Trigger: Qwen4 CPU bring-up showing table gather or page faults above 2% of step time; or the byte-exactness test finding a divergence (then compile llm.asm as the reference).",
   "disposition": "context-only",
   "ledger_ids": [
    "D6-3580-01",
    "D6-3581-03",
    "D6-3582-00"
   ],
   "basis": "Bring-up has to produce the profile first."
  },
  {
   "scan_id": "S24",
   "source_ref": "intake-3601 dive d13; intake-3612 dive w2d; intake-3614 dive w2d; intake-3617 dive w3b",
   "implementation_ref": "handoffs/active/long-context-program.md:L207-L212 @ 5d731fe",
   "mechanism": "KV scorer follow-ups: dense KV2 replay, fused GateSight extraction, Qwen4 estimator",
   "consumer": "handoffs/active/long-context-program.md",
   "application": "No task now. Trigger: the scorer replay reaching within 3 items of the full cache at keep 0.8 (fused extraction, Qwen4 estimator), or a dense model entering the lineup (KV2 replay).",
   "disposition": "context-only",
   "ledger_ids": [
    "D6-3601-00",
    "D6-3612-00",
    "D6-3614-01",
    "D6-3614-02",
    "D6-3617-01"
   ],
   "basis": "The replay box decides whether any of this is worth doing."
  },
  {
   "scan_id": "S25",
   "source_ref": "intake-3579 dive d04; intake-3589 dive d09; intake-3606 dive w2b; intake-3619 dive w3c",
   "implementation_ref": "handoffs/active/quantization-and-low-bit.md:L272,L297 @ 5d731fe",
   "mechanism": "Quantization knowledge: EXL3 upstream version rule, twin-control result, SOAR as control arm",
   "consumer": "handoffs/active/quantization-and-low-bit.md",
   "application": "None; recorded in the entry and cited when the related box runs.",
   "disposition": "context-only",
   "ledger_ids": [
    "D6-3579-00",
    "D6-3589-01",
    "D6-3606-00",
    "D6-3619-00"
   ],
   "basis": "No execution; documentation at Stage 4 through entry dispositions only."
  },
  {
   "scan_id": "S26",
   "source_ref": "intake-3585 dive d08; intake-3608 dive w2c",
   "implementation_ref": "handoffs/active/autokernel-akx-program.md:L213-L221 @ 5d731fe",
   "mechanism": "AutoKernel knowledge: guarded fast path pattern, score-above-bound rule already covered",
   "consumer": "handoffs/active/autokernel-akx-program.md",
   "application": "None; recorded in the entry and cited when the related box runs.",
   "disposition": "context-only",
   "ledger_ids": [
    "D6-3585-02",
    "D6-3608-01"
   ],
   "basis": "No execution; documentation at Stage 4 through entry dispositions only."
  },
  {
   "scan_id": "S27",
   "source_ref": "intake-3581 dive d06; intake-3605 dive w2a",
   "implementation_ref": "handoffs/active/speculative-decoding.md:L254-L256 @ 5d731fe",
   "mechanism": "Kernel knowledge: recurrent-state sizing and Perence fusion claims against Wave 31",
   "consumer": "handoffs/active/kernel-champion-and-promotion.md",
   "application": "None; recorded in the entry and cited when the related box runs.",
   "disposition": "context-only",
   "ledger_ids": [
    "D6-3581-02",
    "D6-3581-04",
    "D6-3605-03"
   ],
   "basis": "No execution; documentation at Stage 4 through entry dispositions only."
  },
  {
   "scan_id": "S28",
   "source_ref": "intake-3583 dive d07; intake-3593 dive d10; intake-3611 dive w2e",
   "implementation_ref": "handoffs/active/model-evaluation-queue.md:L233-L236 @ 5d731fe",
   "mechanism": "Model-queue knowledge: per-file smoke gate pattern, d2t carry at next sync, MTP acceptance cross-check",
   "consumer": "handoffs/active/model-evaluation-queue.md",
   "application": "None; recorded in the entry and cited when the related box runs.",
   "disposition": "context-only",
   "ledger_ids": [
    "D6-3583-02",
    "D6-3593-02",
    "D6-3611-01"
   ],
   "basis": "No execution; documentation at Stage 4 through entry dispositions only."
  },
  {
   "scan_id": "S29",
   "source_ref": "intake-3584 dive d07",
   "implementation_ref": "handoffs/active/speculative-decoding.md:L263 @ 5d731fe",
   "mechanism": "Serving-benchmark knowledge: three-fixture reporting",
   "consumer": "handoffs/active/speculative-decoding.md",
   "application": "None; recorded in the entry and cited when the related box runs.",
   "disposition": "context-only",
   "ledger_ids": [
    "D6-3584-00"
   ],
   "basis": "No execution; documentation at Stage 4 through entry dispositions only."
  },
  {
   "scan_id": "S30",
   "source_ref": "intake-3612 dive w2d",
   "implementation_ref": "handoffs/active/long-context-program.md:L207 @ 5d731fe",
   "mechanism": "Long-context knowledge: KV2 evicts by masking only",
   "consumer": "handoffs/active/long-context-program.md",
   "application": "None; recorded in the entry and cited when the related box runs.",
   "disposition": "context-only",
   "ledger_ids": [
    "D6-3612-01"
   ],
   "basis": "No execution; documentation at Stage 4 through entry dispositions only."
  },
  {
   "scan_id": "S-DEC6-DECLINES",
   "source_ref": "intake-3579 dive d04; intake-3583 dive d07; intake-3584 dive d07; intake-3585 dive d08; intake-3604 dive d14; intake-3609 dive w2c; intake-3611 dive w2e; intake-3613 dive w2d",
   "implementation_ref": "handoffs/active/holds.yaml; handoffs/active/CURRENT-CAMPAIGN.md @ 5d731fe",
   "mechanism": "Engine ports, proof tooling, schedulers and retraining considered and closed",
   "consumer": "none",
   "application": "No application: each row carries its own technical reason in the mapping table",
   "disposition": "declined",
   "ledger_ids": [
    "D6-3579-02",
    "D6-3583-03",
    "D6-3584-03",
    "D6-3585-03",
    "D6-3604-01",
    "D6-3609-01",
    "D6-3611-02",
    "D6-3613-02"
   ],
   "basis": "Each decline names a technical constraint or a measured result, never missing vendor support."
  },
  {
   "scan_id": "D5-S01",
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
    "D5-W3B-03",
    "D5-OP-D4"
   ],
   "basis": "No-go for Qwen4 own-harness RL unless the pilot clears the approved go rule AND the projected 120-step Qwen4 run is under 2 weeks"
  },
  {
   "scan_id": "D5-S02",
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
   "scan_id": "D5-S03",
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
   "scan_id": "D5-S04",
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
   "scan_id": "D5-S05",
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
   "scan_id": "D5-S06",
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
   "scan_id": "D5-S07",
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
   "scan_id": "D5-S08",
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
   "scan_id": "D5-S09",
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
   "basis": "Each row is conditional on a measurement in P19 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today."
  },
  {
   "scan_id": "D5-S10",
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
   "scan_id": "D5-S11",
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
   "scan_id": "D5-S12",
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
   "scan_id": "D5-S13",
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
   "scan_id": "D5-S14",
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
   "basis": "Recorded as the verified basis for the note-12 answer; the operational work is carried by P15."
  },
  {
   "scan_id": "D5-S15",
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
   "basis": "Settled answers or no-port findings; they inform P16/P18/P19 and need no separate work."
  },
  {
   "scan_id": "D5-S16",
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
   "scan_id": "D5-S17",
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
 "actionable_additions": [
  {
   "ledger_id": "D6-3574-00",
   "source": "intake-3574 dive d01",
   "action": "Per-type MMVQ-vs-MMQ crossover sweep on gfx90a for the types upstream leaves on MMVQ up to ne11=8 (Q8_0, Q4_0/Q4_1 if shipped, IQ4_XS), plus Q4_K as a control, on a clean upstream build at or after fda623a with a temporary forced-route knob.",
   "terminal_mapping": "P1 / HIP-MMVQ-MMQ-GFX90A-CROSSOVER-1"
  },
  {
   "ledger_id": "D6-3575-00",
   "source": "intake-3575 dive d02",
   "action": "Measure, on the MI210 with the served q8_0 K / q4_0 V config, the KV byte share and the attention time share of per-token decode and of MTP verify at d64k and d128k (np 1 and np 4) for Qwen3.8-27B and Qwen4-35B-A3B. Take the KV bytes from config arithmetic (attention layers x KV heads x 416 B per token per KV head). Take attention time from rocprof per-kernel time for the FA kernels against total step time.",
   "terminal_mapping": "P4 / KV-ATTN-SHARE-RECEIPT-1"
  },
  {
   "ledger_id": "D6-3575-01",
   "source": "intake-3575 dive d02",
   "action": "Run the Octave PyTorch reference quantizer (vllm/v1/attention/ops/rocm_octave.py @ 678cc6e, Apache-2.0) offline on real K/V dumps from Qwen3.8-27B full-attention layers at 32k-128k. Compare attention-output relative error and next-token KLD (teacher-forced, a few long documents) of octave_k3v3_compact / k3v3 / k3v4 against the production q8_0 K + q4_0 V (Mean KLD 0.001482 recorded at d128k) and q4_0+Hadamard.",
   "terminal_mapping": "P4 / KV-OCTAVE-OFFLINE-QUALITY-1"
  },
  {
   "ledger_id": "D6-3575-02",
   "source": "intake-3575 dive d02",
   "action": "Port Octave to gfx90a in three changes. (a) Replace each __builtin_amdgcn_mfma_i32_16x16x32_i8 (64-bit operands) with two v_mfma_i32_16x16x16i8 on the 32-bit halves, accumulating into the same C (the code states the k-map is free if K and Q share it). Alternatively use one fp16 16x16x16 MFMA with K bytes as 1152-biased fp16 and debias by the sum of q. (b) Replace the decode's fp16-denormal V widening with the...",
   "terminal_mapping": "M1"
  },
  {
   "ledger_id": "D6-3575-03",
   "source": "intake-3575 dive d02",
   "action": "Record in the FTZ knowledge base that a codebook-to-fp16-denormal widening (Octave MI300 decode) is invalid on gfx90a fp16/bf16 MFMA: inputs below 2^-14 flush to +0. The safe equivalent is the 1024+b normal-range widening. Add that P values in fp16 below 2^-14 also flush, so any bias-correction sum must be FTZ-consistent.",
   "terminal_mapping": "P10 / AKX-FTZ-DENORMAL-RULE-1"
  },
  {
   "ledger_id": "D6-3575-04",
   "source": "intake-3575 dive d02",
   "action": "Zen 5 CPU Octave KV decode: vpermb codebook lookup (64 codes per instruction), 3-bit plane unpack by shift/and, vpdpbusd on 128-biased codebook bytes times signed int8 rotated query with a 128*sum(q) debias, and FWHT of q in AVX-512.",
   "terminal_mapping": "M1"
  },
  {
   "ledger_id": "D6-3576-00",
   "source": "intake-3576 dive d03",
   "action": "Download the 4.65 bpw pack (23.4 GB trunk, skip the 41 GB n-gram sidecar) and use its real mixed-K trellis tensors as an EXL3-3a/EXL3-5 fixture: enumerate per-tensor K, record the K histogram by tensor family (shared expert, routed experts, GDN, QSA, MTP).",
   "terminal_mapping": "P5 / EXL3-SAGE-KHIST-FIXTURE-1"
  },
  {
   "ledger_id": "D6-3576-01",
   "source": "intake-3576 dive d03",
   "action": "Do not adopt 0.0290 as a gate. Re-measure only if a same-corpus BF16 reference exists: run the pack in the author's CUDA stack is impossible here, so instead compute KLD of our own EXL3 CPU/MI210 decode of this pack against the lane's BF16 base logits on the REFTRACES split.",
   "terminal_mapping": "M2"
  },
  {
   "ledger_id": "D6-3577-00",
   "source": "intake-3577 dive d03",
   "action": "Fold the 3.27 bpw pack into the same safetensors-header K-histogram probe as the 4.65 pack and diff the two allocations per tensor family.",
   "terminal_mapping": "P5 / EXL3-SAGE-KHIST-FIXTURE-1"
  },
  {
   "ledger_id": "D6-3578-00",
   "source": "intake-3578 dive d03",
   "action": "Reuse the recipe's bench protocol (3 fixed prompts x 4 repeats, 300 tokens, client-side rate from first to last token) as a template when benchmarking Qwen4 DFlash2 on MI210; it is directly comparable only to the author's rows if the prompts are copied from bench.py.",
   "terminal_mapping": "M3"
  },
  {
   "ledger_id": "D6-3578-01",
   "source": "intake-3578 dive d03",
   "action": "Check whether the 40.96 GB BF16 n-gram table per-token gather cost matters on our host (RAM-resident, 1.13 TB) vs the Dec 4 GGUF PLE (14.1-21.8 GB quantized) path.",
   "terminal_mapping": "M2"
  },
  {
   "ledger_id": "D6-3579-00",
   "source": "intake-3579 dive d04",
   "action": "If a Qwen4 EXL3 recalibration/quantization is ever run, use upstream exllamav3 >= v1.5.0 (HEAD 1a572759) and do NOT apply exl3-fast-quant; record that the argmin off-by-1 is absent in v1.6.7 and HEAD.",
   "terminal_mapping": "K1"
  },
  {
   "ledger_id": "D6-3579-01",
   "source": "intake-3579 dive d04",
   "action": "Scope the wave64 HIP quantizer port (already priced 2-4 agent-days in NARIQ-EXL3-FEAS-1) using upstream quantize_tiles_optimized.cuh as the base, and list the exl3-fast-quant ideas as optional stage-2 deltas: 2/4-bit traceback for K=2..4 and warm-started g_scale.",
   "terminal_mapping": "M2"
  },
  {
   "ledger_id": "D6-3579-02",
   "source": "intake-3579 dive d04",
   "action": "Check whether the unfixed global torch.manual_seed pattern in upstream quantize_exl3_batch is a real multi-GPU nondeterminism (two-GPU run twice, compare svh/suh).",
   "terminal_mapping": "decline: the global-seed pattern only matters when one quantization job spans several GPUs; the lane has one MI210 and runs no EXL3 quantizer, so there is nothing to compare"
  },
  {
   "ledger_id": "D6-3580-00",
   "source": "intake-3580 dive d05",
   "action": "Host byte-exactness probe: for Q8_0 weights of the Q38FN/frontdoor shapes, run the fork's mul_mat (iqk Q8_0 zmm on/off, vec_dot path) at ne11 in {1,2,5,8,16,31,32,64} and nth in {1,24,48,96}, byte-compare each (row, token) output across configurations; additionally diff the iqk Q8_0 zmm kernel's int->float and accumulation order against ggml's vec_dot (block-order 8-lane FMA) to record where the association differs.",
   "terminal_mapping": "P7 / CPU-Q8-BATCH-THREAD-BYTE-EXACT-1"
  },
  {
   "ledger_id": "D6-3580-01",
   "source": "intake-3580 dive d05",
   "action": "Do not port q8r_vnni_range or the A5 order to the fork; keep as a reference. Optionally compile llm.asm on a Zen 5 host and run its prefill at -t 1/8/16 to verify the relayed byte-identity and tok/s on the 9655.",
   "terminal_mapping": "M9"
  },
  {
   "ledger_id": "D6-3581-00",
   "source": "intake-3581 dive d06",
   "action": "Probe lone-straggler promotion: in the MI210 np=4 and np=8 bursts, log per-step graph reuse and rebuilds as the active slot count falls to 1, and test promoting the last slot to the np1 graph (reuse the np1-captured graph, not a multi-bucket pool).",
   "terminal_mapping": "P2 / HIP-GRAPH-REUSE-TAIL-PROBE-1"
  },
  {
   "ledger_id": "D6-3581-01",
   "source": "intake-3581 dive d06",
   "action": "Drafter precision A/B measured cold: run the DFlash2/MTP drafter at Q8_0 vs Q4 on gfx90a with the target verify executed immediately before the drafter step, timing the drafter block in us and end-to-end t/s, with drafter weights size vs 8 MB L2 recorded.",
   "terminal_mapping": "M3"
  },
  {
   "ledger_id": "D6-3581-02",
   "source": "intake-3581 dive d06",
   "action": "Size the GDN recurrent state for the served Qwen4/Qwen3.6 hybrid models per slot (layers x heads x dk x dv x bytes) and compare with MI210 8 MB L2 and with per-token weight sweep.",
   "terminal_mapping": "K3"
  },
  {
   "ledger_id": "D6-3581-03",
   "source": "intake-3581 dive d06",
   "action": "CPU lane: hugepage warm-up of a read-only n-gram/PLE table (mmap + MADV_HUGEPAGE + background first-touch, NUMA-local under NPS4).",
   "terminal_mapping": "M9"
  },
  {
   "ledger_id": "D6-3581-04",
   "source": "intake-3581 dive d06",
   "action": "Compare Perence fused HC and parallel-router claims against lane W31C and W31E; no new work.",
   "terminal_mapping": "K3"
  },
  {
   "ledger_id": "D6-3582-00",
   "source": "intake-3582 dive d06",
   "action": "No separate action; the hugepage warm-up item is folded into the intake-3581 monitor actionable.",
   "terminal_mapping": "M9"
  },
  {
   "ledger_id": "D6-3583-00",
   "source": "intake-3583 dive d07",
   "action": "Add context-row extension to the lane's draft_vocab_32k sub-head: at each request add the prompt's most recent ~768 tokens and the anchor token to the scored rows (Basalt's DFlash2 head does this; tqLLM subset head alone does not) and re-run the d1k/d32k ABBA that failed at d32k (acc -4.18 pp).",
   "terminal_mapping": "P8 / MTP-DRAFTVOCAB-CTXROWS-AB-1"
  },
  {
   "ledger_id": "D6-3583-01",
   "source": "intake-3583 dive d07",
   "action": "Add copy-draft-over-MTP-first-draft substitution and record the share of steps using it as an acceptance-by-context diagnostic when measuring MTP at d1k/d8k/d32k, to separate genuine MTP acceptance from copy hits.",
   "terminal_mapping": "M3"
  },
  {
   "ledger_id": "D6-3583-02",
   "source": "intake-3583 dive d07",
   "action": "Adopt the gate pattern: a per-(model file, device) known-answer smoke (five answers incl. an 8.6K needle plus a 4-concurrent check, garbage heuristic) run on MI210 and on CPU before a model_registry.yaml row is marked supported.",
   "terminal_mapping": "K4"
  },
  {
   "ledger_id": "D6-3583-03",
   "source": "intake-3583 dive d07",
   "action": "Port the tensor-core QSA prefill kernel to MFMA.",
   "terminal_mapping": "decline: the repository documents no prefill kernel design to port and its speed figure is a release-card number not found in the repository; the lane already has its own matrix-core attention prefill as the comparison point"
  },
  {
   "ledger_id": "D6-3584-00",
   "source": "intake-3584 dive d07",
   "action": "When the lane benchmarks MI210 Qwen4 (Q38FN) serving, report the three-fixture split (conversation/structured/prose) with acceptance and draft length per fixture, as Basalt's community preset does, rather than one blended tok/s.",
   "terminal_mapping": "K5"
  },
  {
   "ledger_id": "D6-3584-01",
   "source": "intake-3584 dive d07",
   "action": "Evaluate the hottest-first routing-profile pre-placement plus periodic swap rounds against the lane's ClassLRU/RankServe replays (offline, on retained MCT1 traces): add Basalt's decay 0.85 swap-round policy as a comparison arm.",
   "terminal_mapping": "M8"
  },
  {
   "ledger_id": "D6-3584-02",
   "source": "intake-3584 dive d07",
   "action": "Run Basalt's row-invariance idea as a test: batch_identity-style check (each slot's tokens alone vs together, greedy) on the lane's multi-slot MI210 server with experts split CPU/GPU.",
   "terminal_mapping": "M1"
  },
  {
   "ledger_id": "D6-3584-03",
   "source": "intake-3584 dive d07",
   "action": "Port the engine or its NVFP4 kernels.",
   "terminal_mapping": "decline: the engine is built on 4-bit floating-point tensor hardware that the MI210 does not have; the ideas that do transfer (context rows, fixture split, swap policy, row invariance) are kept in their own rows"
  },
  {
   "ledger_id": "D6-3585-00",
   "source": "intake-3585 dive d08",
   "action": "Add a per-kernel-task acceptance file (pre-declared, hash-pinned before the planner runs): equivalence tier EXACT (bitwise on a named case-set hash) or NUMERIC (KLD/NMSE thresholds), permitted change (work split/traversal only vs reduction-order change), output write extents, allowed dispatched kernels/library calls, and the significance rule; the keep gate refuses if the file hash at keep differs from the hash...",
   "terminal_mapping": "P10 / AKX-TASK-ACCEPTANCE-FILE-1"
  },
  {
   "ledger_id": "D6-3585-01",
   "source": "intake-3585 dive d08",
   "action": "Byte-pin the timed artifact: record sha256 of the HIP code object / libggml-hip / CPU shared object in both the correctness leg and the timing leg of a keep, and refuse a keep when they differ or when the digest is missing.",
   "terminal_mapping": "P10 / AKX-ARTIFACT-BYTE-PIN-1"
  },
  {
   "ledger_id": "D6-3585-02",
   "source": "intake-3585 dive d08",
   "action": "Record the guarded-fast-path-with-fallback pattern in the planner seeds: specialize on a runtime precondition (alignment, shape class, table validity, aliasing) and jump to the incumbent path when it fails, so the incumbent stays the semantic reference.",
   "terminal_mapping": "K2"
  },
  {
   "ledger_id": "D6-3585-03",
   "source": "intake-3585 dive d08",
   "action": "Do not pursue Lean/Arm64 proof tooling for HIP or AVX-512; monitor for an x86 release by Tacit or a CDNA semantics in Lean.",
   "terminal_mapping": "decline: the Lean machine model covers Arm64 integer code only, with no x86 or CDNA semantics, and floating point, vector instructions and threads are outside what it proves; equivalence is enforced here by bit-identity and KLD gates"
  },
  {
   "ledger_id": "D6-3589-00",
   "source": "intake-3589 dive d09",
   "action": "Add a local per-tensor twin signal to GGUF-RECIPE-SEARCH: with a frozen reference (BF16 or Q8_0 per the REFTRACES manifest) and the candidate file, dump per-layer hidden-state or per-tensor layer-output error on the search-split tokens and rank candidates by it before full KLD.",
   "terminal_mapping": "P6 / GGUF-RECIPE-LAYER-PROXY-1"
  },
  {
   "ledger_id": "D6-3589-01",
   "source": "intake-3589 dive d09",
   "action": "Record the black-box-vs-targeted-control result as knowledge: scalar-PPL-only controls forfeited most of the gain in the paper's n=4 test.",
   "terminal_mapping": "K1"
  },
  {
   "ledger_id": "D6-3590-00",
   "source": "intake-3590 dive d09",
   "action": "CPU prototype of a CHALICE-style Hessian-aware re-quantizer for one Q4_K tensor (then IQ4_XS): collect full H=XX^T from the reference on calibration tokens for one layer input, start from the llama.cpp imatrix-quantized Q4_K codes, run exact-verifier coordinate/scale moves on d (fp16), dmin, sc/m (0..63) and 4-bit codes, repack to legal Q4_K bytes, verify round-trip through ggml dequantize and compare F and...",
   "terminal_mapping": "P6 / Q4K-HESSIAN-SCALE-REFIT-PROBE-1"
  },
  {
   "ledger_id": "D6-3590-01",
   "source": "intake-3590 dive d09",
   "action": "Track SOAR/ScaleSweep/SoScale/OSFP4 (the other FP4 scale-search papers CHALICE builds on) for a Hessian-aware scale step that is simpler than CHALICE's full sweep.",
   "terminal_mapping": "M2"
  },
  {
   "ledger_id": "D6-3591-00",
   "source": "intake-3591 dive d08",
   "action": "Add timing with rotated input addresses and base-pointer alignments to op-level perf mode (the screen before serving A/B): allocate a pool of input copies larger than L2/L3 (MI210 L2 8 MB; Zen 5 32 MB L3 per CCD) and cycle copies per iteration; report paired median with and without rotation.",
   "terminal_mapping": "P10 / AKX-ADDR-ROTATION-TIMING-1"
  },
  {
   "ledger_id": "D6-3591-01",
   "source": "intake-3591 dive d08",
   "action": "Banned-call and dispatch allowlist scan per kernel task: record dispatched kernel symbols (GPU: roctracer/rocprof kernel names; CPU: nm -u and call-target diff) during the correctness and timed legs and fail if a candidate adds library GEMM/attention routes (rocBLAS, hipBLASLt, AITER, MIOpen), host copies or synchronizations in the timed region, or reuses the incumbent kernel, unless the task's acceptance file...",
   "terminal_mapping": "P10 / AKX-DISPATCH-ALLOWLIST-SCAN-1"
  },
  {
   "ledger_id": "D6-3591-02",
   "source": "intake-3591 dive d08",
   "action": "Add hidden gate cases: a seeded shape/dtype/alignment generator whose seed and outputs are held by the evaluator (analogue of 20 public + 80 hidden), larger than the visible canary set, with a degeneracy check (distinct shapes, non-constant outputs, nonzero read set) before use; a keep needs the hidden set to pass.",
   "terminal_mapping": "P10 / AKX-HIDDEN-CASES-1"
  },
  {
   "ledger_id": "D6-3591-03",
   "source": "intake-3591 dive d08",
   "action": "Scoring: keep S as is (identical to the CANN difference form; descriptive_only); add a compute term to Tsol for compute-bound MFMA/AVX-512 ops (max over bytes/BW and flops/peak, as the six-unit max in T_HW) before using S on prefill GEMMs; keep the tripwire's hold-not-reject on beyond-limit results (cap and attribution review analogue).",
   "terminal_mapping": "M4"
  },
  {
   "ledger_id": "D6-3591-04",
   "source": "intake-3591 dive d08",
   "action": "Content-address the task/case manifest: SHA-256 of each case table and generator revision in the acceptance file so results are comparable only within a revision.",
   "terminal_mapping": "P10 / AKX-TASK-ACCEPTANCE-FILE-1"
  },
  {
   "ledger_id": "D6-3592-00",
   "source": "intake-3592 dive d10",
   "action": "Host check then paired A/B of the hnorm fix on the Qwen4-35B-A3B MTP path: git merge-base --is-ancestor 0a069810 HEAD; if absent cherry-pick the 2-hunk diff onto the fork's qwen4exp.cpp (fork graph_mtp near qwen4exp.cpp:596 per speculative-decoding.md:L30) and run old vs new on MI210 (Q8_0, np=1) and Zen 5 48T (Q8_0, same as Chain #86), reporting acceptance per draft position (pos1/pos2/pos3) plus 0 token diffs...",
   "terminal_mapping": "P9 / QWEN4-MTP-HNORM-AB-1"
  },
  {
   "ledger_id": "D6-3592-01",
   "source": "intake-3592 dive d10",
   "action": "Record nextn.hnorm shape (gguf-dump) for every Qwen4/Q38FN MTP GGUF in the registry before the cherry-pick, and keep an old-binary fallback.",
   "terminal_mapping": "P9 / QWEN4-MTP-HNORM-AB-1"
  },
  {
   "ledger_id": "D6-3592-02",
   "source": "intake-3592 dive d10",
   "action": "Separate A/B on Q38FN (Qwen3.8-Flash-Next + MTP, qwen4exp graph) because its MTP training convention is unknown here.",
   "terminal_mapping": "P9 / QWEN4-MTP-HNORM-AB-1"
  },
  {
   "ledger_id": "D6-3593-00",
   "source": "intake-3593 dive d10",
   "action": "Measure lm_head share of one MTP draft step (rocprofv3 on MI210, perf/ggml graph timing on Zen 5) for the Qwen3.6-35B-A3B-MTP-Q8_0 and Qwen4-35B-A3B-Q8_0 draft graphs, with the fork's existing LLAMA_MTP_DRAFT_VOCAB sub-head as the stand-in for a trimmed head.",
   "terminal_mapping": "P8 / MTP-LMHEAD-SHARE-1"
  },
  {
   "ledger_id": "D6-3593-01",
   "source": "intake-3593 dive d10",
   "action": "Find or train a Qwen3.5/3.6 MTP checkpoint with a trimmed head plus a producer for the d2t GGUF; monitor upstream for a Qwen MTP converter that writes d2t.",
   "terminal_mapping": "M3"
  },
  {
   "ledger_id": "D6-3593-02",
   "source": "intake-3593 dive d10",
   "action": "When the fork next syncs upstream, carry 04b24aa along with any qwen35/qwen35moe MTP changes and confirm no regression for combined GGUFs (d2t absent path).",
   "terminal_mapping": "K4"
  },
  {
   "ledger_id": "D6-3594-00",
   "source": "intake-3594 dive d11",
   "action": "Adopt the test-time-compute adoption receipt: Eval-rigor rule: any test-time-compute (loop/depth/thinking) adoption claim must carry (a) paired per-item outcomes on n>=400 items with exact McNemar p<0.05 and CI lower bound >0, (b) a same-config rerun arm or d=1/identity control reported alongside (observed stock-vs-stock spread must be smaller than the claimed gain), (c) length-truncation-stratified result...",
   "terminal_mapping": "P11 / EV-TTC-ADOPTION-RECEIPT-1"
  },
  {
   "ledger_id": "D6-3596-00",
   "source": "intake-3596 dive d11",
   "action": "Eval-rigor rule/receipt for test-time-compute claims: Eval-rigor rule: any test-time-compute (loop/depth/thinking) adoption claim must carry (a) paired per-item outcomes on n>=400 items with exact McNemar p<0.05 and CI lower bound >0, (b) a same-config rerun arm or d=1/identity control reported alongside (observed stock-vs-stock spread must be smaller than the claimed gain), (c) length-truncation-stratified...",
   "terminal_mapping": "P11 / EV-TTC-ADOPTION-RECEIPT-1"
  },
  {
   "ledger_id": "D6-3597-00",
   "source": "intake-3597 dive d11",
   "action": "Port-evidence threshold for a llama.cpp loop path on qwen4exp: fund the port (est. 3-5 eng-days per LOOPED-FLASH note: virtual layers for core L12..27 with (T-1)*12 GDN + (T-1)*4 QSA state slots, HC entry blender, 4 mixers, per-pass state in spec-decode rollback) only if a paired offline re-score of a published trace set shows n>=400, exact McNemar p<0.05, gain >=2 pp on both-stopped items, AND wall-clock per...",
   "terminal_mapping": "M3"
  },
  {
   "ledger_id": "D6-3598-00",
   "source": "intake-3598 dive d12",
   "action": "GGUF-side reversible overlay loader for the Mubit patch: at load, read the patch (6,144 global row ids + BF16 deltas), keep them in a side table keyed by global PLE row, add delta to the dequantized gathered row in F32 at lookup time (no requantization of the 20.48B-param table), and swap in dequant+delta+requant copies of the four layer 36-39 tail tensors (1.05M params each) from a kept original. Row width 128...",
   "terminal_mapping": "P14 / MEM-QWEN4-PLE-OVERLAY-PROBE-1"
  },
  {
   "ledger_id": "D6-3598-01",
   "source": "intake-3598 dive d12",
   "action": "Ask Mubit for the 512-fact set, prompts, rephrases, baseline definition and the table-only (92%) patch; read EngramEdit (arXiv 2610.10533) as the independent method comparison.",
   "terminal_mapping": "M6"
  },
  {
   "ledger_id": "D6-3599-00",
   "source": "intake-3599 dive d12",
   "action": "Run our own paired harness x sampler A/B on the Qwen4 slot rather than inheriting board ranks; fold the board's 0.2-vs-1.0 hang metric (call past 600 s or 30k tokens) into the receipt.",
   "terminal_mapping": "P12 / HARNESS-QWEN4-SAMPLER-AB-1"
  },
  {
   "ledger_id": "D6-3599-01",
   "source": "intake-3599 dive d12",
   "action": "Watch results/index.json releases for Qwen4 re-runs and per-harness sampler disclosures.",
   "terminal_mapping": "M5"
  },
  {
   "ledger_id": "D6-3600-00",
   "source": "intake-3600 dive d12",
   "action": "Sampler A/B on the Qwen4 slot: 3 temperatures x 2 min_p arms on our own harness tasks.",
   "terminal_mapping": "P12 / HARNESS-QWEN4-SAMPLER-AB-1"
  },
  {
   "ledger_id": "D6-3601-00",
   "source": "intake-3601 dive d13",
   "action": "Offline replay of KV2 scorer (KeyDiff proxy -> probe reconstruction -> max attention) on one long agent prefix at 2/5/10% budgets against the deployed Expected-Attention compaction, with a task-accuracy check, using the existing 60-item AM-PORT-2B-style harness.",
   "terminal_mapping": "M10"
  },
  {
   "ledger_id": "D6-3602-00",
   "source": "intake-3602 dive d13",
   "action": "Build a load-dependent speculation on/off policy table at np=1/4/8 for the Qwen4 MI210 lane and the Zen 5 lane, using existing measurements (Wave 31 non-spec step times: np=1@128k 9.23 ms ITL, np=4@32k 19.75 ms ITL, np=8@32k 29.85 ms ITL, progress/2026-12/2026-12-05-s1.md:L71-L79 @ 5d731fe; DFlash2 np=4 results SPEC-CONF-2 and SPEC-COPY-PROBE-1, speculative-decoding.md:L100-L101 and L124 @ 5d731fe) to locate B*.",
   "terminal_mapping": "P3 / SPEC-NP-ONOFF-CURVE-1"
  },
  {
   "ledger_id": "D6-3602-01",
   "source": "intake-3602 dive d13",
   "action": "Design (not build) a HIP graph cache keyed by (active slot count x spec mode) so a mode or slot-count flip hits a pre-captured graph instead of a rebuild.",
   "terminal_mapping": "P2 / HIP-GRAPH-SLOTMODE-KEY-DESIGN-1"
  },
  {
   "ledger_id": "D6-3602-02",
   "source": "intake-3602 dive d13",
   "action": "Evaluate remaining-step-aware queue ordering for the orchestrator's multi-slot agent traffic as a monitor item.",
   "terminal_mapping": "M7"
  },
  {
   "ledger_id": "D6-3603-00",
   "source": "intake-3603 dive d14",
   "action": "Measure draft-KV byte share and draft-prefill/draft-step time share for Qwen3.8-27B + DFlash2 at np=4/8 x 32k/64k on MI210 (read cache sizes from llama-server load log; draft-step share from existing round trace).",
   "terminal_mapping": "P4 / KV-ATTN-SHARE-RECEIPT-1"
  },
  {
   "ledger_id": "D6-3603-01",
   "source": "intake-3603 dive d14",
   "action": "Adopt only the acceptance-aligned RL recipe as an optional stage for the existing dflash2_ft trainer (path-level reward over accepted prefix) if a DFlash2 retrain is ever funded",
   "terminal_mapping": "M3"
  },
  {
   "ledger_id": "D6-3604-00",
   "source": "intake-3604 dive d14",
   "action": "Run the released Spancast weights (zero-shot) against a Qwen3.8/Qwen4 target on our own agent-code prompts truncated to <=2k tokens, comparing tau to DFlash2/MTP and to our n-gram/suffix path, on a GPU host.",
   "terminal_mapping": "M3"
  },
  {
   "ledger_id": "D6-3604-01",
   "source": "intake-3604 dive d14",
   "action": "Do not port or fund long-context retraining (training code unreleased; 11.2 H100-GPU-h at 2k is the known cost, unknown at 32k+).",
   "terminal_mapping": "decline: training code is unreleased and the published drafter loses its lead beyond 2k-token contexts, while lane agent prompts run to 32k and more"
  },
  {
   "ledger_id": "D6-3605-00",
   "source": "intake-3605 dive w2a",
   "action": "Offline CPU quality probe: run reference_quantize/reference_dequantize (torch CPU) on real Qwen3.8-27B K/V dumps (head 256, rope 64) for k3v4/k3v3/compact, compare per-layer attention-output error and attention-output KLD with q8_0 K / q4_0 V and q4_0+Hadamard",
   "terminal_mapping": "P4 / KV-OCTAVE-OFFLINE-QUALITY-1"
  },
  {
   "ledger_id": "D6-3605-01",
   "source": "intake-3605 dive w2a",
   "action": "Measure KV byte share and attention-kernel time share of decode at d64k/d128k (np 1 and 4, decode and MTP verify) on Qwen3.8-27B under q8_0 K / q4_0 V",
   "terminal_mapping": "P4 / KV-ATTN-SHARE-RECEIPT-1"
  },
  {
   "ledger_id": "D6-3605-02",
   "source": "intake-3605 dive w2a",
   "action": "gfx90a port of the Octave kernels (see dive port plan): arch plumbing, i8 MFMA 16x16x16 pairs, normal-range V widening, flush-aware debias, portable-decode enable for a first correctness tier",
   "terminal_mapping": "M1"
  },
  {
   "ledger_id": "D6-3605-03",
   "source": "intake-3605 dive w2a",
   "action": "Record the CDNA2 rule: fp16 denormal V widening and sub-2^-14 P are flushed by MFMA; the debias sum must use the post-flush value",
   "terminal_mapping": "K3"
  },
  {
   "ledger_id": "D6-3606-00",
   "source": "intake-3606 dive w2b",
   "action": "Do not probe SOAR directly; use as the data-free control arm if the scale-refit probe in the SoScale entry is run (a weight-MSE refit of Q4_K d/dmin/sub-scales vs the imatrix-weighted one).",
   "terminal_mapping": "K1"
  },
  {
   "ledger_id": "D6-3607-00",
   "source": "intake-3607 dive w2b",
   "action": "Scale-only, exact-error-verified re-fit of Q4_K sub-block scales (and d/dmin) on one tensor using the full Hessian block per 32-wide sub-block, codes re-rounded, versus the stock imatrix quantizer; then arm B adds GPTQ-style column compensation.",
   "terminal_mapping": "P6 / Q4K-HESSIAN-SCALE-REFIT-PROBE-1"
  },
  {
   "ledger_id": "D6-3608-00",
   "source": "intake-3608 dive w2c",
   "action": "Specify hidden gate cases as seeded generator output with the seed held by the evaluator outside the planner's reachable paths; require the same coverage spec as visible cases (>=50% non-tile-aligned, prime-biased extents, uniqueness of numel/attrs/value-range, inf/NaN/zero ranges), 4x the visible count, plus a degeneracy check.",
   "terminal_mapping": "P10 / AKX-HIDDEN-CASES-1"
  },
  {
   "ledger_id": "D6-3608-01",
   "source": "intake-3608 dive w2c",
   "action": "Add a score-above-bound review rule already matched by BOUND-AUDIT; no new work.",
   "terminal_mapping": "K2"
  },
  {
   "ledger_id": "D6-3609-00",
   "source": "intake-3609 dive w2c",
   "action": "Write the per-task acceptance file with a pre-declared 'allowed difference' (EXACT bits vs KLD/NMSE tier, write extents, permitted reduction-order change) and a fresh-copy replay: re-apply the candidate onto a pristine anchor tree with reference files byte-checked, then run the gate.",
   "terminal_mapping": "P10 / AKX-TASK-ACCEPTANCE-FILE-1"
  },
  {
   "ledger_id": "D6-3609-01",
   "source": "intake-3609 dive w2c",
   "action": "Do not pursue Lean/proof tooling for HIP/AVX-512 numeric kernels on the strength of this paper.",
   "terminal_mapping": "decline: the proved fragment excludes floating point, vector instructions, threads and input-output, which is all of a numeric GPU or CPU kernel"
  },
  {
   "ledger_id": "D6-3610-00",
   "source": "intake-3610 dive w2b",
   "action": "Only as a second-stage idea: after GGUF-RECIPE-SEARCH has 20+ scored candidates, offline-test 3-5 hand-written or LLM-written per-tensor proxies (e.g. weight-norm x activation-entropy x depth decay, imatrix-weighted weight error) for Spearman >= 0.8 against the scorer KLD; discover nothing new until that baseline exists.",
   "terminal_mapping": "M2"
  },
  {
   "ledger_id": "D6-3611-00",
   "source": "intake-3611 dive w2e",
   "action": "Carry the post's sampler (temp 1.0, top-p 0.95, top-k 20, min-p 0.0) and the non-thinking-sampler caveat into the Qwen4 slot eval request template, and add a bare reasoning_effort:'off' probe to confirm or refute the Jinja HTTP 500 on the lane's Qwen4-35B-A3B.jinja",
   "terminal_mapping": "P12 / HARNESS-QWEN4-SAMPLER-AB-1"
  },
  {
   "ledger_id": "D6-3611-01",
   "source": "intake-3611 dive w2e",
   "action": "Compare lane MTP acceptance per depth (d2 71.63%, AL 2.440) to the post's 59-78.5% at n-max 2 as a plausibility cross-check only",
   "terminal_mapping": "K4"
  },
  {
   "ledger_id": "D6-3611-02",
   "source": "intake-3611 dive w2e",
   "action": "Do not adopt Strata or other custom engines on this evidence; the post shows stock llama.cpp beating Strata on prefill and cache reuse for this model",
   "terminal_mapping": "decline: the post measures stock llama.cpp ahead of the custom engine on prefill and cache reuse for this model, so there is no evidence to adopt another engine"
  },
  {
   "ledger_id": "D6-3612-00",
   "source": "intake-3612 dive w2d",
   "action": "Dense-model scorer replay on MI210: run KVSquaredPress vs kvpress ExpectedAttentionPress on one saved long agent prefix on a dense Qwen3-8B (torch-ROCm HF, eager disabled) at compression_ratio 0.98/0.95/0.90 with a 20-question accuracy check.",
   "terminal_mapping": "M10"
  },
  {
   "ledger_id": "D6-3612-01",
   "source": "intake-3612 dive w2d",
   "action": "Record the masking-only caveat on any bytes-saved arithmetic that cites KV2.",
   "terminal_mapping": "K6"
  },
  {
   "ledger_id": "D6-3613-00",
   "source": "intake-3613 dive w2d",
   "action": "Measure B* on MI210 as a curve: spec on vs spec off at np = 1, 2, 4, 6, 8 on Qwen3.8-27B with the production drafter, the same N requests per np, and report throughput ratio per np (the JS2 toggle_speed-test.sh output format: per-run avg/p50/p90/p95 JCT, throughput).",
   "terminal_mapping": "P3 / SPEC-NP-ONOFF-CURVE-1"
  },
  {
   "ledger_id": "D6-3613-01",
   "source": "intake-3613 dive w2d",
   "action": "Design the HIP-graph reuse key as (padded slot count bucket x spec mode x qlen), with power-of-two slot-count buckets capped (SGLang uses <=128 pow2 buckets, vLLM uses explicit capture sizes); enumerate at most ~8 buckets x 2 modes and measure per-graph memory on MI210.",
   "terminal_mapping": "P2 / HIP-GRAPH-SLOTMODE-KEY-DESIGN-1"
  },
  {
   "ledger_id": "D6-3613-02",
   "source": "intake-3613 dive w2d",
   "action": "Do not port the remaining-step SRTF scheduler or the 5 s metrics loop.",
   "terminal_mapping": "decline: the remaining-step scheduler and its metrics loop target queues of 64 or more concurrent jobs; the lane serves at most 8 slots, where the paper itself shows decode latency and not queueing dominates"
  },
  {
   "ledger_id": "D6-3614-00",
   "source": "intake-3614 dive w2d",
   "action": "GS-27B-SCORE: offline scorer replay on the hybrid 27B. Capture beta, g, //v// for the 48 GDN layers during one prefill of an AM-PORT-2B item (HF-transformers bf16 on host CPU or MI210, hooks only), apply the shipped configs/qwen38_27b/mlp_scorers_umax.npz and gate_heads.json in numpy, emit per-layer keep lists at keep 0.8/0.5/0.2, and score the 60-item AM-PORT-2B harness with the keep list injected into...",
   "terminal_mapping": "P13 / KVC-GDN-SCORER-REPLAY-1"
  },
  {
   "ledger_id": "D6-3614-01",
   "source": "intake-3614 dive w2d",
   "action": "Fused extraction cost check: measure what it takes to emit beta, g and //v// from the GGML gated-delta-net path in llama.cpp (read-only graph output vs hooks) and time the 864->64->1 MLP over 262K tokens on Zen 5 (AVX-512) and MI210.",
   "terminal_mapping": "M10"
  },
  {
   "ledger_id": "D6-3614-02",
   "source": "intake-3614 dive w2d",
   "action": "Qwen4-35B-A3B estimator: run the paper's recipe (LOO labelling on ~2.4K 1K-token documents, 10 MLP groups) on the 35B-A3B.",
   "terminal_mapping": "M10"
  },
  {
   "ledger_id": "D6-3615-00",
   "source": "intake-3615 dive w3a",
   "action": "Extend the existing seeded-fault proof of the AK canary suite into a small mutation-kill table: plant about 20 rule-style mutants (precision: drop fp32 accumulate to fp16 / remove softmax max-subtraction; boundary: delete tail guard, ceil->floor grid; sync: remove barrier / __syncthreads->__syncwarp; index: swap stride; semantic: tie-break flip) in one known-good HIP FA or SOFT_MAX kernel and one AVX-512 kernel,...",
   "terminal_mapping": "P10 / AKX-MUTATION-KILL-TABLE-1"
  },
  {
   "ledger_id": "D6-3615-01",
   "source": "intake-3615 dive w3a",
   "action": "When a NUMERIC-tier check is used (NMSE, KLD<=0.003), record per-case output RMS next to atol-equivalent and fail the case as vacuous if an all-zeros or constant output would pass; use same-sign inputs when scaling magnitudes for stress.",
   "terminal_mapping": "P10 / AKX-MUTATION-KILL-TABLE-1"
  },
  {
   "ledger_id": "D6-3616-00",
   "source": "intake-3616 dive w3a",
   "action": "Add a mechanism-validation field to the keep receipt: for each accepted kernel, record the profiler signature the change was supposed to produce (LDS bytes, VGPR count, instruction mix from llvm-objdump on gfx90a; vector-op mix on Zen 5) and refuse a keep whose signature does not move as declared.",
   "terminal_mapping": "M4"
  },
  {
   "ledger_id": "D6-3617-00",
   "source": "intake-3617 dive w3b",
   "action": "GS-REPLAY (single design, see gatingkv actionable): capture beta/g///v// for the 48 GDN layers on 3 saved prefixes (HF bf16 hooks, CPU or MI210), score with the shipped 27B npz via scorer_scores_serial, and compare against EA scores and controls.",
   "terminal_mapping": "P13 / KVC-GDN-SCORER-REPLAY-1"
  },
  {
   "ledger_id": "D6-3617-01",
   "source": "intake-3617 dive w3b",
   "action": "Qwen4-35B-A3B estimator training (10 of 40 layers) only after Stage B is KEEP.",
   "terminal_mapping": "M10"
  },
  {
   "ledger_id": "D6-3618-00",
   "source": "intake-3618 dive w3b",
   "action": "Fold into GS-REPLAY Stage A/B: add (i) a teacher-forced KL of each keep-set against FULL on the reference answers as the cheap screening metric before any 60-item run, and (ii) an arm that gives EA scores the paper's mass-based per-head budgets instead of uniform keep.",
   "terminal_mapping": "P13 / KVC-GDN-SCORER-REPLAY-1"
  },
  {
   "ledger_id": "D6-3619-00",
   "source": "intake-3619 dive w3c",
   "action": "Do not build a diagonal scale-refit arm separate from stock imatrix; instead use H-Scale's Table 7 style window-recovery metric and Sec 3.4 layer-output-error ladder (max-abs, unweighted, diag-weighted, oracle) as the reporting template for the Q4_K scale-refit probe (see nvlocalhessian actionable).",
   "terminal_mapping": "K1"
  },
  {
   "ledger_id": "D6-3621-00",
   "source": "intake-3621 dive w3c",
   "action": "Scale-only, exact-error Q4_K probe on ONE tensor, CPU only: take a stock-imatrix Q4_K tensor (already quantized with the usual tensor-wide imatrix), capture X (about 4096-16384 tokens) for that layer, build the 256x256 per-super-block Hessian H_b = X_b^T X_b (damped by 0.3 x mean diagonal as ModelOpt does), then re-fit only the 8 six-bit sc and 8 six-bit m values plus fp16 d and dmin per super-block (coordinate...",
   "terminal_mapping": "P6 / Q4K-HESSIAN-SCALE-REFIT-PROBE-1"
  },
  {
   "ledger_id": "D6-3622-00",
   "source": "intake-3622 dive w3d",
   "action": "Run the Part 2 OpenCode vs Pi readout on the Qwen4 slot with three added single-property arms: (a) reasoning_content replay on/off through our /v1; (b) OpenCode str_replace (9 fuzzy replacers) vs Pi multi-edit edits[]; (c) OpenCode with its default ~11 tools vs a 4-tool subset (read, bash, edit, write).",
   "terminal_mapping": "P12 / HARNESS-QWEN4-PROPERTY-ARMS-1"
  },
  {
   "ledger_id": "D6-3622-01",
   "source": "intake-3622 dive w3d",
   "action": "Record Qwen4 sampler (T 1.0 top_p 0.95 top_k 20) explicitly in the OpenCode config for the slot and log harness-sent temperature per call.",
   "terminal_mapping": "P12 / HARNESS-QWEN4-SAMPLER-AB-1"
  },
  {
   "ledger_id": "D6-3623-00",
   "source": "intake-3623 dive w3d",
   "action": "Independent ability check for a GGUF PLE-patch overlay: patched vs unpatched Q8_0, same seeds, paired McNemar: our pinned full198 suite (n=198) plus IFEval 541 prompts or a >=200 slice and a code slice (>=100), plus KLD/top-p agreement on the 10,240-token run; add the EngramEdit-style six tasks only as a comparability row with n>=500 per task (their n=100 cannot resolve a 2-point loss).",
   "terminal_mapping": "P14 / MEM-QWEN4-PLE-OVERLAY-PROBE-1"
  },
  {
   "ledger_id": "D6-3624-00",
   "source": "intake-3624 dive w3d",
   "action": "Add the 'gfx90a fp16/bf16 MFMA flushes denormals; never encode data as fp16 denormals; P<2^-14 also flushes' rule to the kernel keep-gate checklist, citing the PyTorch note and the EXL3 proof.",
   "terminal_mapping": "P10 / AKX-FTZ-DENORMAL-RULE-1"
  },
  {
   "ledger_id": "D6-3625-00",
   "source": "intake-3625 dive w4a",
   "action": "Amend W3A-01 (mutation-kill table): when a mutant survives the gate, run a bounded structured-value witness search before counting it as equivalent: the 21 value-policy battery (zeros, near-zero/denormal, extreme magnitude, sign patterns, sparsity, last-element and tail boundary, cancellation rows) x 3 seeds, about 100 cases; report survivors as 'unresolved' (not 'equivalent') and keep them out of the kill-rate...",
   "terminal_mapping": "P10 / AKX-MUTATION-KILL-TABLE-1"
  },
  {
   "ledger_id": "D6-3626-00",
   "source": "intake-3626 dive w4a",
   "action": "Amend the numeric tier from a global NMSE / policy threshold to a per-element derived bound for the semantics-preserving kernels: compute in float64 the case result v and S_i = sum/terms/ (same data with /w/,/a/), accept /o-v/ <= B_i with B_i = (K_blocks+2) u32 S_i (worst-case, no zero-mean assumption; u32=2^-24) + u_out/v_i/, where u_out is the output format's unit roundoff (half-ulp store), plus a deterministic...",
   "terminal_mapping": "P10 / AKX-NUMERIC-TIER-ELEMENT-BOUND-1"
  },
  {
   "ledger_id": "D6-3626-01",
   "source": "intake-3626 dive w4a",
   "action": "One-minute MI210 calibration run: on gfx90a, measure the signed accumulation error of fp16-input MFMA (16x16x16 f16, and the i8 variant for exactness) against float64 on same-sign positive inputs for K=256..16384, test whether the accumulator is biased toward zero (numoracle's truncation test) and fit block period b; and test flush of fp16 subnormal inputs. Decide from it whether the truncation charge...",
   "terminal_mapping": "P10 / AKX-NUMERIC-TIER-ELEMENT-BOUND-1"
  },
  {
   "ledger_id": "D6-3627-00",
   "source": "intake-3627 dive w4a",
   "action": "Amend the independent ability check of the GGUF n-gram/PLE patch overlay (d12 Probe 2 / w3d item 3) to add five measurements it does not yet name: (a) full-answer decode scoring, not first-token rank, with strict EM and boundary-aware hit reported separately; (b) at least two unseen paraphrase forms per fact, scored per arm tail-only / table-only / both; (c) a same-relation unwritten-entity control set (n>=50,...",
   "terminal_mapping": "M6"
  },
  {
   "ledger_id": "D5-W1A-01",
   "source": "intake-3513",
   "action": "Add optional levers[].chain_timeline (schema amd-ai-lab.chain_timeline.v1: unit 'us', window decode_token/moe_block, shape string, before/after {commit, launches, span_us, kernels[{k,start_us,dur_us}]}, saved_us, n_windows, internal{trace paths + sha256}) and render it in renderLeverRows (app.js:527-555 @ d6f22d3) as a static two-lane SVG row (colspan=6) under the lever. NO prologue_us field and NO launch-gap segment (not observable on MI210). First fix the source drift: data/serving_scoreboard.json has 8 levers / 6 eras vs 28 / 12 in catalog.json, so running export_amd_ai_lab.py today would drop 20 levers. Exporter needs no code change (levers pass through; chain_timeline.internal is stripped by strip_internal). Seed row: 'Wave 5 (Ink2+35g)' cc512e8cd from /mnt/raid0/llm/tmp/c26-campaign-20261130/w5_ink2_trace_{off,on} (reproduces the row's 3,581.8 -> 3,346.2 GPU ms exactly). Done when: node --check app.js, node tests/browser.cjs and one rendered strip whose saved_us equals the trace recomputation.",
   "terminal_mapping": "P16 / AMD-AI-LAB-CHAIN-TIMELINE-1"
  },
  {
   "ledger_id": "D5-W1A-02",
   "source": "intake-3513",
   "action": "Preserve the raw rocprofv3 before/after kernel_trace.csv pairs behind lever rows: copy (zstd) + sha256 the scratch traces (89 under /mnt/raid0/llm/tmp/s1-q4-fuse/, plus c26-campaign w5_ink2_trace_off/on) into epyc-inference-research data/ or a retained-raw dir, keyed by commit SHA, not wave label (S1 'Wave 23' in C27-r9 and s1-q4-fuse/wave23_* are different levers). Capture the missing OFF trace for Wave 16A (GGML_HIP_Q8MF_TRIPLE_W16A=0, same binary 5eca1729e, Qwen3.6 tg128@d1024) so its row has a pair.",
   "terminal_mapping": "P16 / AMD-AI-LAB-TRACE-RECEIPTS-1"
  },
  {
   "ledger_id": "D5-W1A-03",
   "source": "intake-3513",
   "action": "Qwen4 MI210 PLE host prefetch: the n-gram row ids are already computed host-side in llm_graph_input_ple::set_input (qwen4exp.cpp:1556-1626 @ 23309c0d1, single PLE layer :72), so gather the ple_n_heads x n_tokens rows from the host table in set_input into a small pinned staging input (or launch the H2D on a second HIP stream at graph start with an event wait at the PLE layer) instead of the mid-graph CPU GET_ROWS split. Gates: GGML_SCHED_DEBUG split count drops by the PLE split; bit-exact logits vs default-PLE; then np=1 d1k/d32k and MTP d2 tg on MI210 vs default-PLE (75.62 / 60.46 t/s) and vs the pending all-HBM PLE ablation.",
   "terminal_mapping": "M16"
  },
  {
   "ledger_id": "D5-W1A-04",
   "source": "intake-3513",
   "action": "Size the gfx90a substitute for PDL on the Qwen4 hyper-connection chain (combine+norm -> down+SiLU -> up+gate-mix -> router GEMM; in-house k_q4hc_mix / cmix8 / router kernels): (1) microbenchmark a 2-kernel dependent chain vs the fused kernel under HIP-graph replay to get the per-boundary cost in us (the 'saved' the dashboard can quote); (2) in the fused or persistent (atomic generation barrier, Wave 14B-Fix pattern) kernel, issue the next stage's weight loads before the barrier spin. Drop at the first gate if per-boundary cost is < 1 us.",
   "terminal_mapping": "P19 / QWEN4-HC-CHAIN-FUSION-SIZING-1"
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
   "terminal_mapping": "K7"
  },
  {
   "ledger_id": "D5-W1A-07",
   "source": "intake-3520",
   "action": "Forward-port llama.cpp PR #33702 (merge a105b192467c; reshape the MTP eh_proj input to 2D) as one commit onto the llama.cpp-experimental Qwen4 branch. Gates: test-llama-archs -a qwen4exp (CPU) + test-backend-ops; identical greedy text MTP on/off; then MI210 and CPU 24T pp2048/pp8192 with MTP on vs off (expect the MTP prefill overhead to shrink; decode unchanged).",
   "terminal_mapping": "P19 / QWEN4-MTP-EHPROJ-PR33702-PORT-1"
  },
  {
   "ledger_id": "D5-W1B-01",
   "source": "intake-3515",
   "action": "MI210 hand-off microbench (K1b/K1e equivalent): (a) llama.cpp HIP per-layer graph-split cost with a tiny per-layer CPU island (-ot norm weights=CPU) on a dense model, np=1, tg128; (b) a single-workgroup HIP spin kernel on hipHostMalloc fine-grained coherent memory vs a BAR-mapped device buffer, 8 KB payload round trip, n=2,000. Output: us per hand-off, p99. Gate: if (b) <= 10 us and (a) >= 100 us, file a design note that the C24 cpu-share collapse floor is scheduler hand-off, not CPU compute.",
   "terminal_mapping": "M12"
  },
  {
   "ledger_id": "D5-W1B-02",
   "source": "intake-3515",
   "action": "Offline CPU-only gate for Q38FN before any MI210 build: build an IQ2_XXS-routed-expert + served-UD-IQ4_XS-rest hybrid GGUF, measure r=0 KLD vs the UD-IQ4_XS reference (A/A floor alongside), then emulate r=3 top-gate replacement via an eval callback (port of the source's moe-emulate). Proceed only if r=3 KLD is within a predeclared multiple of the A/A floor AND the projected MI210 decode (IQ2 resident, 31.9 GiB) beats the in-house 76.68 t/s moe-cache hybrid.",
   "terminal_mapping": "M12"
  },
  {
   "ledger_id": "D5-W1B-03",
   "source": "intake-3515",
   "action": "Record: do not pursue IQ2-resident + CPU-corrected experts for Qwen3.6/Qwen4-35B-A3B (Q8_0 fits the MI210) or DS41F (IQ2 copy ~130 GiB > 64/128 GiB). The Qwen4 MI210 slowdown (0.467x vs Qwen3.6 at np=1 d1k) is the open all-HBM PLE ablation, which fits without any correction scheme.",
   "terminal_mapping": "K9"
  },
  {
   "ledger_id": "D5-W1B-04",
   "source": "intake-3515",
   "action": "Note for any MI210 IQ2-expert decode path: IQ2 matvec kernels copy a 2-8 KB grid into LDS per workgroup, which dominates on 512-input expert rows (source: IQ2_S down 55 us vs Q2_K 9 us on B580); check the HIP mmvq IQ2_XXS/IQ2_S path with the 256x8 expert shapes in test-backend-ops perf before choosing IQ2 over Q2_K.",
   "terminal_mapping": "K8"
  },
  {
   "ledger_id": "D5-W1C-01",
   "source": "intake-3517",
   "action": "Prototype an nth-independent CPU FA split-KV: chunk count fixed (e.g. 192 chunks, divisible by 24/48/96, or a fixed chunk length) and merged in chunk order, so boundaries depend on kv_active only (ops.cpp:14105 @ 32a68f0 today uses ceil(kv_active/nth)). Gate ladder: (1) logits md5 identical at 24T/48T/96T on Q38FN UD-IQ4_XS d32k np1 and MTP verify D4; (2) test-fa-rowexact passes; (3) tg within -1% of current split-KV per lane (ABBA n>=3).",
   "terminal_mapping": "P18 / CPU-FA-SPLITKV-NTH-INVARIANT-1"
  },
  {
   "ledger_id": "D5-W1C-02",
   "source": "intake-3517",
   "action": "Add a unit test that pins bitwise equality of the Q8_0 x86 vec_dot variants that nth can select (nrc=1 AVX-512 VNNI path, nrc=2 2x2 path, tinyBLAS Q0 for n>=2) on random blocks, plus a mul_mat thread sweep (nth 1/24/48/96, FA split-KV off) asserting identical output bytes.",
   "terminal_mapping": "P18 / CPU-LOGIT-HASH-DETERMINISM-PROBE-1"
  },
  {
   "ledger_id": "D5-W1C-03",
   "source": "intake-3517",
   "action": "Do not port the A5 one-rounding-per-block Q8_0/Q4 dot to ggml-cpu: accuracy-only (author 12-20% lower mean error vs f64), no decode speed on a BW-bound path, and it changes every logit, forcing a re-baseline of all bit-exact receipts.",
   "terminal_mapping": "K8"
  },
  {
   "ledger_id": "D5-W1C-04",
   "source": "intake-3516",
   "action": "No port. Record that ea7512b's lever (keep K+1<=4 MTP verify on split-KV decode attention at >=512 ctx) is already covered by HIP vec FA parallel_blocks + combine on MI210 and by CPU split-KV for verify rows (GGML_CPU_FA_SPLIT_KV_MAX_N).",
   "terminal_mapping": "K8"
  },
  {
   "ledger_id": "D5-W1C-05",
   "source": "intake-3517",
   "action": "Watch the announced follow-up VNNI PR (author's fork claims 1.5-2.6x prompt on Zen 4/SPR) for its block-sum VNNI kernel; re-read only if it reports prompt throughput above llama.cpp on the same host.",
   "terminal_mapping": "M14"
  },
  {
   "ledger_id": "D5-W1D-01",
   "source": "intake-3521",
   "action": "Answer note-12: record in-house adapter build cost as ~93 B300-hours wall-GPU per adapter (200 steps x 7 min x 4 GPUs) on hardware (B300, FP8-class) not in this host, and token cost as a 0.2-1.8M/step range, not the 1.1-1.8M point estimate; recommend adopt-published-adapter + BF16 merge path over in-house training.",
   "terminal_mapping": "K7"
  },
  {
   "ledger_id": "D5-W1D-02",
   "source": "intake-3521",
   "action": "Verify the Inkling-2-Mini-codex-adapted-GGUF Q8_0 file size (card says ~28 GB vs ~290 GB expected for 276B) via HF file listing before any download or planning.",
   "terminal_mapping": "P15 / HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1"
  },
  {
   "ledger_id": "D5-W1D-03",
   "source": "intake-3521",
   "action": "Re-poll the Qwen4 harness-adapter live api/state when adapter checkpoints or evals appear; treat the inline thread's eval and progress claims (intake-3535) as unverified author claims until then.",
   "terminal_mapping": "M11"
  },
  {
   "ledger_id": "D5-W1E-01",
   "source": "intake-3525",
   "action": "Run an 8-rollout x ~10-group SMOKE of the in-house loop first (rollout on llama.cpp Q8_0 + F16 LoRA, rescoring on MI210 PyTorch) and measure: seconds per group (collection vs optimization), completion tokens/group, and per-turn /logprob_llama - logprob_torch/ drift against intake-3525's 0.2-nat rule, before committing the 50-group run.",
   "terminal_mapping": "P15 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1"
  },
  {
   "ledger_id": "D5-W1E-02",
   "source": "intake-3525",
   "action": "Define the held-out readout as 150 tasks (not 100) with paired seeds, bootstrap CI over task sources, and a pre-registered rule: go only if the paired CI LOWER bound >= +5 pp and point >= +10 pp; if the admissible-task pool cannot supply 150 held-out + 30 train, record the shortfall and expected CI half-width (~+/-8 pp at n=100 from intake-3524's +/-6.7 at n=150).",
   "terminal_mapping": "P15 / HARNESS-ADAPTER-LOCAL-PILOT-1"
  },
  {
   "ledger_id": "D5-W1E-03",
   "source": "intake-3525",
   "action": "Preflight the stack pieces the pilot needs that are not evidenced here: (a) LFM3 arch support in the frozen-production-adjacent experimental llama.cpp, (b) a ROCm PyTorch + PEFT env on MI210 with LFM3 conv-layer fallback (HF run needed a patched causal_conv1d), (c) per-token logprob + exact token-id capture from llama-server.",
   "terminal_mapping": "P15 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1"
  },
  {
   "ledger_id": "D5-W1E-04",
   "source": "intake-3539",
   "action": "Adopt intake-3539's TITO capture contract (exact prompt/completion token IDs + per-token logprobs + loss mask) as the schema for the in-house llama.cpp rollout recorder.",
   "terminal_mapping": "P15 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1"
  },
  {
   "ledger_id": "D5-W1E-05",
   "source": "intake-3537",
   "action": "Do not pursue bitwise rollout/trainer matching for the pilot; log the drift distribution (mean/max /dlogp/ per turn) as a measured number instead and revisit only if drift exceeds the 0.2-nat replay rule on >50% of turns.",
   "terminal_mapping": "K7"
  },
  {
   "ledger_id": "D5-W1F-01",
   "source": "intake-3526",
   "action": "Offline probe: replay NoteTaker's suffix-return advantage (rl/advantage.py logic, ~30 lines) on existing orchestrator episodic logs (strategy_store / raw-log) to test whether 'later-task payoff' credit differs from next-task credit on our data; CPU only, no training.",
   "terminal_mapping": "M15"
  },
  {
   "ledger_id": "D5-W1F-02",
   "source": "intake-3526",
   "action": "Do not schedule an SFT+RL notebook-writer run; record 70 h x 8 H200/benchmark as the cost anchor.",
   "terminal_mapping": "K9"
  },
  {
   "ledger_id": "D5-W1F-03",
   "source": "intake-3540",
   "action": "If D5-W1F-01 proceeds, clone read-only and port rl/advantage.py + tests/test_notetaker.py advantage cases; do not run the Slime stack.",
   "terminal_mapping": "M15"
  },
  {
   "ledger_id": "D5-W1F-04",
   "source": "intake-3527",
   "action": "Smallest probe: take an existing EV/AutoPilot best-of-N pool with deterministic pass/fail labels, compute (a) public-filter-only choice, (b) per-generator pass-rate prior, (c) perfect-chooser headroom; only if headroom >= ~5 pp run the local-judge arm on a quarter lane. Report gain next to headroom.",
   "terminal_mapping": "M17"
  },
  {
   "ledger_id": "D5-W1F-05",
   "source": "intake-3528",
   "action": "Add per-rollout (task, success, completion tokens, wall time, truncation) logging to the first 30x8 LFM3 pilot pass; run offline replay of uniform vs 2-wave token-priced allocation and report zero-gradient-group share and failed/success length ratio. Adopt a live allocator only if >=30% of groups are degenerate AND failure/success wall-clock ratio >=2.",
   "terminal_mapping": "P15 / HARNESS-ADAPTER-LOCAL-PILOT-1"
  },
  {
   "ledger_id": "D5-W1G-01",
   "source": "intake-3543",
   "action": "Run the offline top-r correction KLD probe (CPU only, no MI210 grant): Qwen3.6-35B-A3B base arm = IQ2_XXS/Q2_K expert copy, high arm = Q4_K_M (README reference) and Q8_0; masked double mul_mat_id so the router's top-r (r=0,1,2,3, plus a RapidMoE-style score-threshold arm) take the high copy; KLD on 10,240 tok wiki.test.raw with the A/A floor; stop-on-answer if r=3 KLD <= 0.4x the r=0 KLD (README ratio is 0.020/0.064=0.31), stop-on-futility at the 5,120-token look if r=3 gives <25% relative KLD reduction.",
   "terminal_mapping": "P19 / MOE-TOPR-CORRECTION-KLD-PROBE-1"
  },
  {
   "ledger_id": "D5-W1G-02",
   "source": "intake-3543",
   "action": "Only if D5-W1G-01 passes: gfx90a microbench of one per-layer GPU<->CPU activation round trip (pinned buffer + flag, hipLaunchHostFunc vs polling) with two samples during load; need <= ~50 us/layer to keep sync under ~20% of decode as in RapidMoE Sec 4.2.",
   "terminal_mapping": "M12"
  },
  {
   "ledger_id": "D5-W1G-03",
   "source": "intake-3543",
   "action": "Record in the DS41 evaluation that no resident-base residual scheme fits a 64 GB MI210 for DS41 (~214 GB at 1.75 bpw, ~252 GB at 2.06 bpw, derived from the 519 GB MXFP4 file) and that the measured pure-CPU 96T np=1 20.65 tok/s outranks the hybrid arms already run; keep DS41-W-57 scoped to attention/shared/MTP offload.",
   "terminal_mapping": "K9"
  },
  {
   "ledger_id": "D5-W1G-04",
   "source": "intake-3544",
   "action": "Keep low-rank HBM-resident compensators (rank 16-32, ~1-3% of expert bytes) as the alternative arm in D5-W1G-01 only if the CPU-recompute arm fails the sync gate.",
   "terminal_mapping": "K9"
  },
  {
   "ledger_id": "D5-W1G-05",
   "source": "intake-3545",
   "action": "Close the Qwen4-35B-A3B '>64 GB' question: finish the already-open all-HBM PLE ablation in QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 (PLE IQ4_NL 11.52 GB on HBM on top of 37.09 GiB peak fits 64 GB) instead of any offload mechanism; the 0.467x np=1 d1k slowdown is host-mmapped PLE sync, not expert bandwidth.",
   "terminal_mapping": "K9"
  },
  {
   "ledger_id": "D5-W1H-01",
   "source": "intake-3530",
   "action": "After EA-POOL-SCREEN files its verdict: if it says 'scoring' (pooled/ChunkEA arms beat random-span), add one arm = a write-time learned router probe for the 16 global layers of Qwen3.8-27B: per (layer, KV group) logistic W_R on the layer input x_t, trained offline on the frozen model with Ark's sampled-query objective turned into a keep label (key's share of attention mass from /Q/=10 sampled later queries, captured with the dense-teacher sampler in scripts/lsa/lsa_pca_capture.py), scored on the same AM-PORT-2B 60 items at keep 0.8/0.5 versus EA. If the verdict is 'mechanics', do not build it: a router without Ark's fold cannot fix eviction; the fold's training-free analog is AM's beta/value refit (AM-PORT-4).",
   "terminal_mapping": "M13"
  },
  {
   "ledger_id": "D5-W1H-02",
   "source": "intake-3530",
   "action": "When goombalab/ark publishes code, read the packed-attention decode kernel and the log-space linear prefill/decode kernels and record (a) whether intra-chunk scores run as max-shifted matmuls (MFMA-portable on gfx90a) or per-element logsumexp, and (b) the ragged per-group work partition; no port before that.",
   "terminal_mapping": "M13"
  },
  {
   "ledger_id": "D5-W1H-03",
   "source": "intake-3546",
   "action": "Record Raven as architecture knowledge only (RSM routing/forgetting decomposition; NIAH-3 collapse at 32K as the fixed-state limit that justifies Ark's KV cache). No build, no run.",
   "terminal_mapping": "K9"
  },
  {
   "ledger_id": "D5-W1H-04",
   "source": "intake-3529",
   "action": "Record Hybrid-Recast (intake-3529, PDF-only, stays stage1-unverified) as knowledge only: no local conversion, and cite none of its figures or mechanisms until a verifiable read exists.",
   "terminal_mapping": "K9"
  },
  {
   "ledger_id": "D5-W1I-01",
   "source": "intake-3518",
   "action": "Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 case list with TensorLean's upstream bug triggers: ne>=2^31 offset-overflow shapes, split-KV num_splits==1 + NaN-poisoned outputs, zero-length (seqlen_q/k==0, empty page table, head_dim==0), all -inf leading block rows, varlen with seqused only.",
   "terminal_mapping": "P18 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1"
  },
  {
   "ledger_id": "D5-W1I-02",
   "source": "intake-3533",
   "action": "Add a bounded CPU probe row: Dasheng-0.6B + Qwen3-8B L-3 states + closed-form ridge on AudioCaps (1,200 fit / 100 test, 100-way R@5, shuffled control, 3 seeds), pass bar R@5 >= 40% and shuffled <= 8%; stop-on-futility if R@5 < 15% after seed 1.",
   "terminal_mapping": "M18"
  },
  {
   "ledger_id": "D5-W2A-01",
   "source": "intake-3547",
   "action": "Amend D5-W1A-01 (dashboard chain_timeline strip): draw our own two-lane before/after strip in Figure 3's visual grammar (kernel bars, ghost outline for removed dispatches, 'saved' bracket) but (1) no 'launch gap' and no 'setup before wait' fills, (2) x-axis in measured us from a rocprofv3 kernel_trace window with n, (3) bracket labeled with measured saved_us and n, (4) do not copy vLLM's JS constants (abstract, internally inconsistent units). The gfx90a 'replacement for PDL' shown is (a) fusion (N bars collapse to 1) and persistent-kernel prefetch only as a shorter dur; not (b) a launch attribute.",
   "terminal_mapping": "P16 / AMD-AI-LAB-CHAIN-TIMELINE-1"
  },
  {
   "ledger_id": "D5-W2A-02",
   "source": "intake-3548",
   "action": "Correct D5-W1A-05's premise and replace its census with a timing: on llama-server @ v11 the target verify sampler runs on the CPU (server-context.cpp:2876-2877 @ 32a68f07a); only the draft top-k(10) is backend-offloaded (speculative.cpp:907-912, common.h:339). Fold into SPEC-GRAM.1 part (1) (speculative-decoding.md:115 @ d6f22d3): time the full CPU sampler step at verify batch n_max+1 (vocab 248320, T 1.0, top-k 20, top-p 0.95) on Qwen3.8-27B+DFlash2 np1 (MI210) and Qwen3.6-35B-A3B MTP (CPU 24T), plus logits D2H bytes and us per step from an existing rocprofv3 trace. Stop rule: sampler + D2H < 1% of step -> close knowledge_only.",
   "terminal_mapping": "P19 / SPEC-VERIFY-CPU-SAMPLER-TIMING-1"
  },
  {
   "ledger_id": "D5-W2A-03",
   "source": "intake-3548",
   "action": "Conditional on D5-W2A-02 >= 3% of step: port the hierarchical-maxima exact top-k/top-p (levels max-16/max-256, 512-bin histogram tier pick, 64-bit (ordered logit, index) keys, top-p mass from FP32 block sums + FP64 merge) as a ggml HIP backend sampler that emits compact (id, logit) lists for verify rows, and lift the server-context.cpp:2876 'multiple samples per batch' TODO. Launch plainly, one WG per CU (104 on MI210), never cooperatively. Gate: bit-exact kept sets vs CPU sampler on captured verify rows, PIT/KS gate (SPEC-PIT.1), then step-ms A/B.",
   "terminal_mapping": "M14"
  },
  {
   "ledger_id": "D5-W2A-04",
   "source": "intake-3549",
   "action": "Record the answer to 'what replaces PDL on gfx90a': (a) fusion / persistent kernel with in-kernel prefetch before a barrier - the D5-W1A-04 route is the only one. (b) a HIP launch attribute: none documented; hipExtAnyOrderLaunch only drops ordering, has no wait/signal, and is noted unsupported on GFX9xx. (c) nothing: no. Keep ggml's PDL wrappers CUDA-only (common.cuh:119-134 @ 32a68f07a) and do not budget any launch-flag experiment.",
   "terminal_mapping": "K8"
  },
  {
   "ledger_id": "D5-W2A-05",
   "source": "intake-3548",
   "action": "Record a persistent-kernel launch rule: vLLM measured that on ROCm a cooperative launch goes to a separate device queue and slowed every kernel of the following HIP-graph replays (+15.6% ITL at c1, ~20 us per call, MI355X), so it launches grid-barrier kernels plainly with one program per CU. Apply to any gfx90a persistent/grid-barrier kernel (Wave 14B-Fix style) and to the dormant cooperative backend-sampling softmax (softmax.cu:637-651 -> hipLaunchCooperativeKernel @ 32a68f07a). Before any use of hipLaunchCooperativeKernel on MI210, run a 2-arm microbenchmark (cooperative vs plain launch of the same kernel inside a replayed HIP graph, n>=20 replays) to see whether gfx90a shows the same queue penalty.",
   "terminal_mapping": "M14"
  },
  {
   "ledger_id": "D5-W2B-01",
   "source": "intake-3550",
   "action": "CPU determinism receipt probe in Vosti Table-1 style on an experimental CPU build (never the frozen v11 store): same prompts (n>=20, kv>=512 and <512), greedy full-logit hash compared across nth in {24,48,96}, batch/ubatch sizes, and cold vs prefix-cache-warm; count bitwise-matched pairs / total, with FA split-KV on and off. Stop on first mismatch pair family (confirms) or on all-match at kv>=512 (overturns the code-reading finding).",
   "terminal_mapping": "P18 / CPU-LOGIT-HASH-DETERMINISM-PROBE-1"
  },
  {
   "ledger_id": "D5-W2B-02",
   "source": "intake-3554",
   "action": "Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 with Racer's four blind-spot canaries for fused-vs-unfused HIP/CPU kernels: (1) poison-fill (NaN / 0xFF pattern) output and scratch buffers before launch, (2) red-zone guard bands around output allocations checked after launch, (3) boundary-value inputs at threshold equality and -inf rows, (4) below-tolerance mutation: seeded eps-level formula fault (e.g. +eps vs -eps) that the tolerance must still reject, using a float64 reference, plus self-comparison of one kernel across launch configs (split count / tile).",
   "terminal_mapping": "P18 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1"
  },
  {
   "ledger_id": "D5-W2B-03",
   "source": "intake-3554",
   "action": "Monitor for an AMDGCN-capable symbolic or bitwise equivalence checker (ingest arXiv 2609.11356 and 2609.19611 first); do not build a PTX-to-GCN port of Racer.",
   "terminal_mapping": "M14"
  },
  {
   "ledger_id": "D5-W2C-01",
   "source": "intake-3551",
   "action": "Record the pilot-trainer decision: AsyncGRPOTrainer is vLLM-contract-bound; for 1-GPU MI210 + CPU llama.cpp rollouts use a minimal synchronous GRPO loop with trainer-side rescoring (intake-3525 design) rather than adopting AsyncGRPO; keep AsyncGRPO as the reference for staleness/importance-ratio semantics.",
   "terminal_mapping": "K7"
  },
  {
   "ledger_id": "D5-W2C-02",
   "source": "intake-3551",
   "action": "If AsyncGRPO is still wanted: preflight whether generate_one_turn(prompt_ids) override plus llama-server token-id/logprob capture and a LoRA reload path can satisfy the trainer processed-logprob check (cost estimate; do not run).",
   "terminal_mapping": "M11"
  },
  {
   "ledger_id": "D5-W2C-03",
   "source": "intake-3552",
   "action": "Do not build rollout-tree allocation into the 400-rollout pilot; revisit only if the pilot shows >50% zero-variance groups and the task pool grows well past 30.",
   "terminal_mapping": "M11"
  },
  {
   "ledger_id": "D5-W2C-04",
   "source": "intake-3553",
   "action": "For the pilot, reuse base-model screening pass rates to drop tasks with pass rate 0 or 1 before training (filter_prompt-style), rather than implementing Pilot-Commit; log frac of zero-std groups as a futility look.",
   "terminal_mapping": "P15 / HARNESS-ADAPTER-LOCAL-PILOT-1"
  },
  {
   "ledger_id": "D5-W2C-05",
   "source": "intake-3556",
   "action": "Fetch the PDF (aclanthology.org/2026.findings-emnlp.2050.pdf) and extract models, datasets and abstraction-library sizes before any design use; tie to the NoteTaker offline probe D5-W1F-01 as a retrieval-only baseline.",
   "terminal_mapping": "M15"
  },
  {
   "ledger_id": "D5-W2D-01",
   "source": "intake-3555",
   "action": "Keep the Fujitsu PHOTON December press release (intake-3532) as monitor: when the release or a paper is fetchable, check its claims against the disclosure list in the verified critique (intake-3555): same-backbone quality, batch/concurrency/precision, and a GQA/MLA baseline.",
   "terminal_mapping": "M16"
  },
  {
   "ledger_id": "D5-W2D-02",
   "source": "intake-3555",
   "action": "Record the TPM-vs-wall-clock caveat as a measurement-shape note: any vendor 'per GPU' multiple is not a serving number until batch, concurrency, precision are stated.",
   "terminal_mapping": "K9"
  },
  {
   "ledger_id": "D5-W2D-03",
   "source": "intake-3557",
   "action": "Cheap head-importance probe (training-free): ablate each KV head of the 16 global layers on a frozen Qwen3.8-27B using a synthetic KV-retrieval probe and rank heads; use ranking as per-head keep-ratio prior for Expected Attention (after EA-POOL-SCREEN verdict). No distillation.",
   "terminal_mapping": "M13"
  },
  {
   "ledger_id": "D5-W2D-04",
   "source": "intake-3557",
   "action": "Do not plan local conversion of any production model by this recipe; revisit only if a released converted checkpoint of a model we already serve appears.",
   "terminal_mapping": "K9"
  },
  {
   "ledger_id": "D5-W2D-05",
   "source": "intake-3558",
   "action": "Knowledge only: add HAM next to Ark as 'jointly trained surprise-routed KV + RNN'; no local experiment. Revisit only if a released HAM checkpoint at >=7B or a conversion recipe appears.",
   "terminal_mapping": "K9"
  },
  {
   "ledger_id": "D5-W3A-01",
   "source": "intake-3567",
   "action": "Record as settled: on the ROCm 6.2 MI210 stack the PDL replacement is (a) fusion or (b) a persistent kernel that prefetches before an in-kernel barrier; (b') two kernels on two CU-disjoint streams (hipExtStreamCreateWithCUMask) with an in-kernel producer flag is the same principle split across dispatches and is only deadlock-free with disjoint CU masks. No hipLaunchKernelEx, no programmatic attribute; the programmatic graph-edge enum has no device trigger. Budget no launch-flag or graph-edge PDL experiment.",
   "terminal_mapping": "K8"
  },
  {
   "ledger_id": "D5-W3A-02",
   "source": "intake-3567",
   "action": "Re-check trigger: when the MI210 stack moves off ROCm 6.2, grep the installed hip_runtime_api.h for hipLaunchKernelEx, hipLaunchAttributeProgrammatic*, and a declared hipTriggerProgrammaticLaunchCompletion. Only if all three exist: a 30-minute probe on gfx90a of a two-kernel chain (producer trigger early, consumer prologue = weight load) in a captured graph, n>=20 replays, metric = consumer start minus producer end from rocprof timestamps (lower is better), stop on first replay showing no overlap.",
   "terminal_mapping": "M14"
  },
  {
   "ledger_id": "D5-W3A-03",
   "source": "intake-3559",
   "action": "Extend AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (autokernel-akx-program.md:L49 @ d6f22d3; HIP arm PASS 2026-12-04, CPU arm open) with a cross-config reduction-order canary. For each touched float-reduction op (SOFT_MAX, FLASH_ATTN_EXT, MOE_WEIGHTED_REDUCTION, RMS_NORM), run two or more launch configs of the same kernel (block size, split count / parallel_blocks, nth on CPU) on the paper's +L/-L/r cancellation inputs: r on an otherwise empty axis, the pair walked along it. Classify configs into bitwise classes by where r is absorbed. On gfx90a use fp16-NORMAL magnitudes (r >= 2^-14 with L scaled to keep r below half an ulp of fp32 at L), because MI200 fp16 MFMA flushes subnormals. Metric: number of bitwise classes per op versus configs that the keep gate treats as interchangeable (lower is better). Stop when every touched op is classified. Region: MI210 one slot plus one CPU quarter, minutes.",
   "terminal_mapping": "P18 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1"
  },
  {
   "ledger_id": "D5-W3A-04",
   "source": "intake-3559",
   "action": "Monitor for a code release of the AMDGCN bitwise-equivalence checker. If released: run it on hipcc --save-temps AMDGCN for gfx90a of the C27 FA and mmf (f16/bf16 MFMA) kernels in two configs each, and grade it against the D5-W3A-03 canary classes (sound = no over-merge). Skip MMQ int8 MFMA bodies: integer accumulation is exact, so only their float epilogues matter.",
   "terminal_mapping": "M14"
  },
  {
   "ledger_id": "D5-W3A-05",
   "source": "intake-3562",
   "action": "Smallest adoption step for fused-vs-unfused HIP/CPU gates: add an output-location-targeted adversarial canary to AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1. For each fused op versus its unfused reference chain, pick locations = first/last element written by the first and last workgroup, wave64 boundary lanes 63/64 of workgroup 0 (CPU: first/last thread chunk and the 16-lane AVX-512 tail), first/last tensor element. For each chosen location, zero all inputs outside its read set and fill its read set with large-magnitude opposite-sign values (float64 reference), then compare at the gate tolerance. Prove it with a seeded off-by-one reduction bound (Dirigo Figure 2 class) that random inputs miss. Metric: seeded faults caught (higher better) and false positives on current champions (must be 0).",
   "terminal_mapping": "P18 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1"
  },
  {
   "ledger_id": "D5-W3B-01",
   "source": "intake-3561",
   "action": "Build the EPYC llama.cpp full-logit hash probe from Vosti's harness shape on an experimental CPU build (never the frozen v11 store): seeded token-id prompts (BOS first, no special ids), lengths straddling page/chunk boundaries (Vosti uses 33 lengths 17..8193 for batch, ubatch budgets 64..1024, prefill/decode lengths 257/8192/32768, 128 output tokens), relations batch (np slots, companions, fresh process singleton), chunk (-ub), prefill-vs-decode (teacher-forced prefill of prompt+y[:i]), cold vs warm prompt cache; add the EPYC axes nth 24/48/96 and split-KV chunk on/off. Compare every float32 bit of the full vocabulary row (sha256 per row, byte compare), require witnesses (positive cached-token count, observed batch>1, real chunking) else mark INVALID not PASS. Metric: matched pairs / total, higher better. Stop on first mismatch family; all-match at kv>=512 overturns the code-read chunk=ceil(kv_active/nth) claim.",
   "terminal_mapping": "P18 / CPU-LOGIT-HASH-DETERMINISM-PROBE-1"
  },
  {
   "ledger_id": "D5-W3B-02",
   "source": "intake-3560",
   "action": "Add near-tie margin logging to the D5-W3B-01 probe at zero extra runs: at every step where the paired logits rows differ, record top1-top2 margin of the reference row and whether argmax changed, then report mismatches by margin bucket. This tests the MarginGate premise on our stack without adopting its policy.",
   "terminal_mapping": "P18 / CPU-LOGIT-HASH-DETERMINISM-PROBE-1"
  },
  {
   "ledger_id": "D5-W3B-03",
   "source": "intake-3563",
   "action": "For the pilot, record the following in the pilot spec: sample rollouts with temperature only (top_k=0, top_p=1, no min_p) or log the truncation mask, because the blog's Source-2 mismatch makes the importance ratio undefined for masked tokens; and have the trainer rescore old-policy logprobs itself (llama.cpp Q8_0 CPU sampler logprobs and PyTorch bf16 trainer logprobs differ), carrying an explicit per-sample policy-version tag.",
   "terminal_mapping": "P15 / HARNESS-ADAPTER-LOCAL-PILOT-1"
  },
  {
   "ledger_id": "D5-W3B-04",
   "source": "intake-3563",
   "action": "Do not adopt any of the 16 libraries for the 2-day pilot. Keep Atropos (HTTP environment-server, single-GPU PyTorch trainer, peft LoRA adapter-only sync) as the only shim candidate; estimate, do not build, the llama-server adapter.",
   "terminal_mapping": "M11"
  },
  {
   "ledger_id": "D5-W3B-05",
   "source": "intake-3564",
   "action": "Write the harness adapter's rollout log in TrainingTrace shape (node_id, prompt_token_ids, completion_token_ids, per_token_logps, loss_mask) so pilot data is portable to HarnessAsyncGRPOTrainer or a custom GRPO loop later; do not adopt the trainer for the pilot.",
   "terminal_mapping": "P15 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1"
  },
  {
   "ledger_id": "D5-W3B-06",
   "source": "intake-3565",
   "action": "Smallest G&A probe for the 27B (analysis only, no EA change): forward-only head ablation on the 16 global layers using 64 seeded KV-retrieval prompts of 20-30 pairs (no-trailing-space answer scoring). Stage 1 layer screen: ablate whole layer, 16 configs. Stage 2: per-head ablation inside the top 4 layers (about 96 heads if 24 query heads per layer, count unverified). Output: per-head accuracy drop table. Then add ONE arm to a future EA-POOL-SCREEN-style row: protect top-k G&A heads from eviction (or give them a larger keep budget) vs uniform, on the AM-PORT-2B 60-item harness. Futility look: if the top 4 layers' heads each drop accuracy less than 5 points when ablated, G&A concentration is absent on the GDN hybrid and the arm is dropped.",
   "terminal_mapping": "M13"
  },
  {
   "ledger_id": "D5-W4A-01",
   "source": "intake-3568",
   "action": "Pilot plan: adapt the file-based sync contract (trainer writes versioned adapter dir atomically; rollout server loads by path; versioned names so no cache mixes policies) with a llama-server SHIM, not TRL AsyncGRPO. Rollout server must be restarted per version or an experimental-branch /lora-adapters load-by-path patch built; estimate cost before choosing.",
   "terminal_mapping": "M11"
  },
  {
   "ledger_id": "D5-W4A-02",
   "source": "intake-3568",
   "action": "Log per-token old-policy logprobs and token ids from llama-server (n_probs>=1 + post_sampling_probs=false for raw logprob, return_tokens=true) and verify trainer-side rescoring ratio ~1 on a fixed set before any RL step; ratio-near-1 here came from same-engine serving and does not transfer.",
   "terminal_mapping": "P15 / HARNESS-ADAPTER-PILOT-PREFLIGHT-1"
  },
  {
   "ledger_id": "D5-W4A-03",
   "source": "intake-3568",
   "action": "Adopt the metrics-driven bottleneck diagnostic (rollout_wait_s, backpressure_s, queue occupancy) in any sync pilot loop",
   "terminal_mapping": "K7"
  },
  {
   "ledger_id": "D5-W4A-04",
   "source": "intake-3569",
   "action": "If a full-weight (non-LoRA) RL run is ever proposed, estimate Q8_0 block-change fraction from real consecutive checkpoints (measure, don't assume 27.5%) before building a delta shim",
   "terminal_mapping": "M11"
  },
  {
   "ledger_id": "D5-W4B-01",
   "source": "intake-3570",
   "action": "Add a numeric-class column to the AK keep gate at AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (autokernel-akx-program.md:L49 @ d6f22d3). Every touched HIP op leg gets one class. (a) INT-EXACT (i8 MFMA core, dequant to_float/GET_ROWS): bit-exact against the CPU scalar reference. (b) FMA-CHAIN (f32/f64 MFMA, VALU fma): bit-exact against CPU only with a matched-order reference, otherwise envelope. (c) FTZ-MULADD (f16/bf16 MFMA): bit-exact against the pinned GPU champion config, plus an FTZ-aware envelope against CPU. Extend the D5-W3A-03 cross-config canary with the bf16 vs bf16_1k instruction switch (mma.cuh:L1286 vs L1293 @ 32a68f0) as a config dimension. Keep every probe product and every C value FP32-normal (>=2^-126), not just the fp16 inputs.",
   "terminal_mapping": "P18 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1"
  },
  {
   "ledger_id": "D5-W4B-02",
   "source": "intake-3570",
   "action": "Bounded probe of FA P-tail FTZ bias on the default v11 HIP verify-attention path. fattn-gqa-verify RF7/PREC=0 stores p=exp(s-m) as _Float16 for f16 MFMA P*V, while row-sum l adds f32 p (fattn-gqa-verify.cu:L250-252, L305 @ 32a68f0). Any p < 2^-14 is fp16-subnormal and is flushed by gfx90a MFMA_F16, so the numerator drops mass the denominator keeps: a one-sided shrink of /O/ (engineering inference). Gate 1 (CPU only, minutes): on real Q*K logits from a recorded 32K and 128K prompt, or a llama-eval-callback dump, compute per row the fraction of l contributed by p < 2^-14. Gate 2 (one GPU op case, about 10 min) runs only if the median row fraction is >= 1e-4: FLASH_ATTN_EXT with those logits, PREC=0 vs PREC=1 vs CPU, metric = mean signed relative error of /O/ (lower is better). Gate 3 runs only if gate 2 exceeds the A/A floor: KLD at 32K. Stop on futility if gate 1 gives a fraction < 1e-6 on all shapes.",
   "terminal_mapping": "P18 / FA-VERIFY-P-TAIL-FTZ-PROBE-1"
  },
  {
   "ledger_id": "D5-W4B-03",
   "source": "intake-3570",
   "action": "Extend AKX-ALL-31.QDEC (autokernel-akx-program.md:L424 @ d6f22d3) in two ways. (i) Add an offline zero-GPU count: over the enumerated (code x scale/min) space of every served type, count the dequantized values with /x/ < 2^-14. gfx90a MFMA_F16 flushes these on the f16-MFMA routes (Q8_MF=2/4 in-register dequant, ggml-cuda.cu:L2382-2384 @ 32a68f0; FA V dequant in gv7). (ii) Make the HIP mul_mat identity bound FTZ-aware for those routes by reusing fp16_ftz_aware_k_scaled_oracle from EXL3-MFMA-FP16-ENV-1 (quantization-and-low-bit.md:L67, L280).",
   "terminal_mapping": "P18 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1"
  },
  {
   "ledger_id": "D5-W4B-04",
   "source": "intake-3570",
   "action": "Read the MMA-Sim CDNA2 model and its tests/equivalence/test_<arch>.py (MIT; install pip mmasim in an isolated venv after reading it). Then run the CDNA2 equivalence test on our MI210 to confirm MI210 = MI250X numerics. Estimated about 1 h of GPU in one granted slot. Stop on answer: pass or fail. If it passes, adopt MMA-Sim as the CPU-side instruction oracle for f16/bf16/f32 MFMA unit tests in the keep gate.",
   "terminal_mapping": "P18 / MMASIM-CDNA2-MI210-EQUIV-1"
  },
  {
   "ledger_id": "D5-W4B-05",
   "source": "intake-3571",
   "action": "Knowledge only: record in the EXL3/FTZ evidence that the vendor confirms MI200 MFMA_F16/BF16/BF16_1K FTZ, and that the MIOpen alt-impl flags are convolution-only and inapplicable to ggml HIP. Fix-lever preference on gfx90a: input scaling or the f32 MFMA route ahead of an fp16 to bf16 cast.",
   "terminal_mapping": "K8"
  },
  {
   "ledger_id": "D5-W5A-01",
   "source": "intake-3572",
   "action": "Add 3572 as the second, independent, MI210-validated source behind the FTZ-MULADD class (group 4 for f16/bf16_1k, 2 for plain bf16; flush after every op) in the numeric-class column of the keep gate; note scope limits (fp16/bf16 only).",
   "terminal_mapping": "P18 / AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1"
  },
  {
   "ledger_id": "D5-W5A-02",
   "source": "intake-3573",
   "action": "Make the D5-W4B-04 run concrete: isolated venv with ROCm PyTorch>=2.9 + ninja + mmasim 2.1.2 + mmasim-kernels; run tests/equivalence/test_amd_cdna2.py with trials raised (e.g. 10000) on one MI210 slot; if it passes, adopt MMA-Sim as CPU-side MFMA oracle for the FTZ-MULADD keep-gate leg. Add targeted FTZ-boundary vectors from 3572.",
   "terminal_mapping": "P18 / MMASIM-CDNA2-MI210-EQUIV-1"
  },
  {
   "ledger_id": "D5-W5A-03",
   "source": "intake-3573",
   "action": "Keep i8 MFMA (MMQ) legs on INT-EXACT enumeration; MMA-Sim has no i8 model.",
   "terminal_mapping": "K8"
  },
  {
   "ledger_id": "D5-INT-01",
   "source": "integrator Stage-2 finding (validate_intake.py L847-874, 2026-12-05)",
   "action": "Fix write_anchor_marks so replacing a block-style anchor_mark also removes its child lines, with a regression test; memoise extraction so a full anchor check is not about 35 minutes.",
   "terminal_mapping": "P17 / INTAKE-ANCHOR-MARK-ORPHAN-FIX-1"
  },
  {
   "ledger_id": "D5-INT-02",
   "source": "integrator Stage-2 finding (data/serving_scoreboard.json vs catalog.json, 2026-12-05)",
   "action": "Fix the AMD AI Lab exporter drift (8 levers / 6 eras in the scoreboard vs 28 / 12 in the catalog) before any new lever field; add a count-drift test.",
   "terminal_mapping": "P16 / AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1"
  },
  {
   "ledger_id": "D5-OP-D4",
   "source": "operator decision D4 (Dec 5 Stage-3 review, 2026-12-06)",
   "action": "File an exploratory box that scopes an own-harness Qwen4-35B-A3B RL adapter run (QLoRA, PLE on host, the pilot's synchronous loop) and projects its 120-step wall time from the pilot's measured seconds-per-step, gated on the local pilot.",
   "terminal_mapping": "P15 / HARNESS-ADAPTER-QWEN4-OWN-RL-EXPLORE-1"
  }
 ],
 "steering_reconciliation": [
  {
   "seq": 1,
   "stage": 1,
   "verbatim": "## Scope\n\nScope: Dec 6 morning brief. The operator requested 15 X posts plus one GitHub repo. The repo, MisaZhu/ewokos, was judged a GrapheneOS side-quest item and is handled in the graphene-root brief, not here. The 15 posts' external sources are on the command line. Three of them are KB re-encounters, kept because the operator requested them: jasontitus/loopedqwen (KB intake-3122, now with a Qwen4 loop), arXiv 2605.23872 (KB intake-1269, cited by the Looped-Qwen4 rebuttal) and nvdriver (KB intake-3290; the repo moved from QuixiAI to the nvdriver org). Two threads carry original material that no static page holds, so they are distilled below as inline sources: the @AestherML sampling post, and the @selzer25 Perence thread remarks. Three requested items are off-substrate and kept short as requested: Apple GPU ISA, Forge (a Rust compiler) and nvdriver. Watched account @superalesha contributed llm.asm PR #137 (KB intake-3057/3058, flagged as a new version: an AVX-512 VNNI prefill kernel). His posts were commentary. Current project context: Wave 31 Super-Champion 97163a1a5 (Wrap-Up #100) and the open HIP-graph reuse break when the active slot count changes. INF-88 AMD upstream contribution is active, and the orchestrator's Dec 4 packets P9–P11 have landed.\n\n## INLINE SOURCE 1\n\nlocator: inline:operator-paste-2026-12-06-aestherml-qwen4-sampling (distilled from the X post by @AestherML, 2026-12-04 20:26 UTC, and its attached settings screenshot; to be recorded as url: inline:aestherml-qwen4-sampling, source_type: blog, discovered_via: input, with a locator_note; author claims under External Content Quarantine)\nauthor/date: @AestherML (self-described AI researcher), 2026-12-04\nbrief: Dec 6\n\n> SOURCE-QUARANTINE: {url: \"inline:aestherml-qwen4-sampling\", retrieved: \"2026-12-06T00:00:00Z\", sha256: \"operator-paste\"}\n\n```text\n# Qwen4-35B-A3B sampling recommendations (author claims)\n- Claim: wrong sampling parameters are the most damaging mistake when running an open-weight model.\n- Recommended for Qwen4 35B: temperature 0.6 to 1.0; top_p 0.95; top_k 20; min_p 0.05 to 0.15 ('absolutely do not set to 0').\n- The author's own UI settings (screenshot): temperature 0.60, top_p 0.95, min_p 0.15, repeat penalty 1.00, DRY 1, draft tokens Auto; top_k left blank; reasoning effort unset in the shot.\n- Gaps: no measurements, no benchmark or failure examples; an opinion post. A related measured data point exists elsewhere: the HF Harness Leaderboard found Qwen4 loops until timeout at temperature 0.2 (Mistral Vibe harness).\n```\n\n## INLINE SOURCE 2\n\nlocator: inline:operator-paste-2026-12-06-selzer25-perence-thread (distilled from the X thread by @selzer25, 2026-12-05 20:19 UTC, his self-replies through 2026-12-06 02:59 UTC, and his follow-up post 2026-12-06 03:33 UTC; complements business.pcific.ai/blogs/perence; to be recorded as url: inline:selzer25-perence-thread, source_type: blog, discovered_via: input, with a locator_note; author claims under External Content Quarantine)\nauthor/date: @selzer25 (CTO, PCIFIC), 2026-12-05\nbrief: Dec 6\n\n> SOURCE-QUARANTINE: {url: \"inline:selzer25-perence-thread\", retrieved: \"2026-12-06T00:00:00Z\", sha256: \"operator-paste\"}\n\n```text\n# Perence thread remarks beyond the blog (author claims)\n- Headline: Qwen4-35B-A3B at 1,083 tok/s end-to-end single-stream on one RTX 5090 (198 tok/s on day one, 24 versions later, 5.46x); lossless speculative decoding.\n- Concurrency: 1,083 tok/s is one user. 16 concurrent users give 1,439 tok/s total (~66 tok/s median each). The target is 32 concurrent users at ~270+ tok/s each.\n- Comparison with Basalt, as he states it: roughly tied single-stream (1,080 vs 1,083 tok/s), but Basalt batches much better (5,581 tok/s across 32 streams vs 1,439 across 16) and reads prompts faster (32.7K tok/s). Perence's focus is serving: 270 ms drafter boot, 706 ms non-weight boot, 32.8 ms warm text TTFT, 0.26 ms 4K prefix restore, 214 ms with 3 photos, scale-to-zero ZDR hosting.\n- Weights and memory: a vanilla NVFP4 port of the 35B MoE core, ~22 GB. The ~20 GB FP8 Engram/n-gram table never changes during decode, so it is mmap'd straight from safetensors and a low-priority background warm-up pulls it into host RAM with 2 MiB hugepages; lookups then hit RAM, not disk.\n- Context: 64K is the sweet spot on 32 GB; more 'crumbles'. Not tested at 1M.\n- Kernel notes (reply in Chinese): NVFP4 runs on the 5090's 5th-gen FP4 tensor cores; hot model state is kept in the 96 MiB L2; each decode step replays as one full CUDA Graph with Programmatic Dependent Launch. NVFP4 uses 16-value blocks with FP8 scales vs MXFP4's 32-value power-of-two scales. A 4090 port would need FP8 or INT4.\n- Follow-up correction (2026-12-06 03:33 UTC): the post 'made it sound too good to be true' and lacked benchmarks; the engine is unfinished, heavily tuned for the PCIFIC stack rather than general use, now optimising for batch 32 (then 64); closed source for now; recommends Basalt as the open-source option.\n- Gaps: closed source, no independent reproduction, single vendor stack.\n```",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "context-only",
   "plan_ref": null,
   "reason": "Scope and inline-source statement; it set what was ingested (31 inputs, 3 re-encounters) and is not itself an action."
  },
  {
   "seq": 2,
   "stage": 1,
   "verbatim": "**1. llama.cpp PR #33448, HIP Vega20 MMVQ-to-MMQ crossover for speculative verify** (github.com/ggml-org/llama.cpp/pull/33448, merged 2026-12-05). On gfx906 (MI50), ggml_cuda_should_use_mmvq() now switches to MMQ at ne11 >= 5 for Q4_0/Q4_1 and at ne11 >= 6 for Q3_K/Q4_K/Q5_K/Q6_K/IQ4_XS/Q8_0. Before the change, MMVQ_PARAMETERS_GCN dropped to nwarps=1 at ne11 5..8 and re-decoded weights per column, so pp8 ran slower than pp16. Reported on Qwen3.8-27B: pp6 +24.8%, pp7 +27.0%, pp8 +38.6% on Q4_0 (80.99 -> 112.23 t/s); pp8 +33.9% on UD-Q4_K_XL (66.75 -> 89.41 t/s); 185/185 MUL_MAT tests pass. Target hardware is gfx906 only (cc == GGML_CUDA_CC_VEGA20); it does not run on gfx90a as merged, but the same dispatch function governs the gfx90a path.\n(Specifically: the per-quant MMVQ->MMQ batch crossover for verify batches ne11 = 2..8; whether MMVQ on gfx90a also falls to nwarps=1 and re-decodes per column at ne11 5..8; measure the crossover for Q8_0, Q4_K_M and IQ4_XS at T=4 verify and np=4/8 on the Super-Champion branch.)\nValue: INF-50 DFlash2/MTP verify-batch throughput and the Wave 31 np=4/8 concurrent lanes; INF-88 AMD upstream contribution (a gfx90a crossover PR with measured numbers would be cheap and mergeable); KLD gates unaffected (dispatch-only).\nExtract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules. Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P1",
   "reason": "Item 1: per-type crossover sweep with the T=4, np=4/8 end-to-end leg the operator asked for."
  },
  {
   "seq": 3,
   "stage": 1,
   "verbatim": "**2. Octave KV, a native 3-bit KV cache for AMD GPUs in vLLM** (rocm.blogs.amd.com/software-tools-optimization/octave-kv/README.html, 2026-12-04; vLLM PR #59774, RFC #59773). Each (token, KV head) vector gets random sign flips and a Walsh-Hadamard transform over 256 dims, then a fixed Lloyd-Max 3- or 4-bit codebook with one norm-preserving fp16 scale. QK runs as int8 WMMA/MFMA (v_mfma_i32_16x16x32_i8 on MI300) straight from packed codes, with one scale per 64-dim block. PV runs in fp16 with the V scale folded into the probabilities. Eight loader waves unpack 16-token tiles into double-buffered LDS ahead of sixteen compute waves. Reported: one MI300X holds 7.01M tokens vs 3.60M with AITER fp8. Four RX 7900 XTX hold 2.07M vs 446k with fp16 (4.6x). GSM8K is 92.4 vs 91.8 fp16. At 380k tokens NLL rises 0.0015 nats over fp16. MI300X per-layer decode is 65 vs 103 us at 128k. Head size 256 only for now. Runs only on gfx942 and gfx1100; the backend refuses to start on other GPUs. Not gfx90a.\n(Specifically: Hadamard rotation plus fixed Gaussian Lloyd-Max codebook for K and V; 4-codes-per-int32 unpack to int8 in registers feeding int8 MFMA (gfx90a has v_mfma_i32_16x16x16i8 and v_mfma_i32_32x32x8i8, not the 16x16x32 form); V-scale folded into softmax; producer/consumer wave split with double-buffered LDS; whether the fp16-denormal codebook trick holds on CDNA2 MFMA denormal handling; Qwen4 QSA layers are only 10 of 40, so measure the KV share before investing.)\nValue: kv-cache-program / KV compaction and the long-context Q4 lanes (d64k-d128k); a format candidate beside Q8_0 KV with KLD gates.\nExtract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules. Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P4",
   "reason": "Item 2: KV share measured before investing, then the offline quality check; port is monitor M1; denormal rule is a P10 box."
  },
  {
   "seq": 4,
   "stage": 1,
   "verbatim": "**3. SAGE-EXL3 quants of Qwen4-35B-A3B** (huggingface.co/vcruz305/Qwen4-35B-A3B-SAGE-REXL3-4.65bpw, huggingface.co/vcruz305/Qwen4-35B-A3B-SAGE-REXL3-3.27bpw, github.com/vcruz305/Qwen4-35B-A3B-SAGE-EXL3-recipe; operator-requested via @ViC305 post, 2026-12-05). Mixed-precision EXL3 with per-tensor K values (self-describing on the trellis); the SAGE method is unpublished. Reported vs BF16 (full vocab, float64 logits): 4.65 bpw KLD 0.0290, top-1 93.70%, 21.81 GiB on device. 3.27 bpw KLD 0.0581, top-1 91.06%, 16.16 GiB. The 38.15 GiB BF16 n-gram table is unquantized and host-resident or streamed. KV is ~6,195 B/token at Q4 and ~11,827 B/token at Q8 across the 10 QSA layers plus MTP. The recipe measures 77.4 tok/s single-stream with DFlash2 on a DGX Spark (126.2 on code; MTP 61.7). The post claims 52.6% lower KL than EXLR8, 54.8% lower than TensorFold TFQ, 61.5% lower than Unsloth Q4_K_XL and 45.9% lower than official FP8 (an author-extended chart). CUDA only (ExLlamaV3/TabbyAPI); does not run on gfx90a or the CPU.\n(Specifically: per-tensor variable-K trellis allocation as a bit-budget policy; keeping the n-gram/PLE table unquantized BF16 in host RAM; KLD/top-1 measured against BF16 with float64 logits as the comparison protocol for your GGUF recipes.)\nValue: INF-80 EXL3 CPU/MI210 implementation (a quality target for EXL3-LB1b and EXL3-4 MFMA) and GGUF-RECIPE-REFTRACES/KLD gates (compare Q8_0/Q4_K_M/IQ4_XS KLD on Qwen4 against 0.029/0.058).\nExtract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules. Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P5",
   "reason": "Item 3: per-tensor K allocation read from the packs; the card KLD figures are not adopted as a gate because dataset and token count are unstated (M2)."
  },
  {
   "seq": 5,
   "stage": 1,
   "verbatim": "**4. exl3-fast-quant** (github.com/MiaAI-Lab/exl3-fast-quant; operator-requested via @MiaAI_lab post, 2026-12-05, quoting her 2026-12-03 launch). Bit-exact speedups for ExLlamaV3's trellis quantizer. The quantize_tiles kernel is 2.47x faster at K=2, 2.17x at K=3 and 1.83x at K=4 (0 bit diffs across 32 K x codebook instantiations). A 2-layer MoE conversion runs 2.04x faster end-to-end (1,348.4 -> 661.7 s at chunk 32), or 1.78x with -5.65 GiB peak VRAM at chunk 24. A multi-GPU RNG race is fixed. v1.1.0 (2026-12-03) fixes an upstream argmin_cost off-by-1 read (tile MSE -0.20% at K=2, -0.12% at K=3, -0.04% at K=4, opt-out flag kept for parity). It adds closed-form post-LDLQ per-column sv rescaling (proxy_err -0.53% to -0.68%) and a warm-started g_scale search (1.55-1.59x). Caveats: an X community note says most kernel changes have been in mainline ExLlamaV3 in some form since 2026-09-12. The 2026-12-05 post claims 'higher quality quants' and shows an unpublished screenshot claiming a 1.1T MoE at 2.5 bpw (2.2 TB -> 363 GiB) with '6-8 bit-grade fidelity' over 203,778 held-out tokens in 11 domains; nothing released. CUDA only.\n(Specifically: bit-packed Viterbi traceback edges (2/4/8 bits per edge by K), branchless packed half2 argmin, 4- or 8-wide per-thread work with zero spills, the argmin off-by-1 fix, and the closed-form Hessian-optimal scale fold; all apply to any EXL3 quantizer port, on HIP or AVX-512.)\nValue: INF-80 EXL3 (quantizer correctness and speed if you quantize Qwen4 EXL3 yourself); check the upstream off-by-1 against whatever EXL3 code INF-80 vendors.\nExtract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules. Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "K1",
   "reason": "Item 4: the off-by-one is fixed upstream since 2026-09-12 and the lane vendors decode only; recorded as a version rule, quantizer port in M2."
  },
  {
   "seq": 6,
   "stage": 1,
   "verbatim": "**5. llm.asm PR #137, AVX-512 VNNI batched Q8_0 prefill** (github.com/alesha-pro/llm.asm/pull/137, merged 2026-12-05 23:01 UTC, contributor jpr5; watched: @superalesha repo; KB intake-3057/3058, new version). On AVX-512 VNNI CPUs the batched Q8_0 prefill kernel runs 16 rows x 16 tokens with vpdpbusd, doing the same one-float-step-per-block arithmetic as #134, so output is byte-identical. Other CPUs keep the AVX2 path. Results on Qwen3-0.6B Q8_0 (667-token prompt then 64 tokens, best of 5-7, one thread per core):\n- EPYC 9R14 (Zen 4): prefill 438 -> 750 tok/s at 8T and 500 -> 661 at 16T, vs llama.cpp b12855 at 742 and 1,237. Decode 48.9 / 83.9 vs llama.cpp 60.0 / 104.5.\n- Sapphire Rapids: 253 -> 610 at 8T, vs llama.cpp 1,002.\n- Zen 2 (no VNNI): unchanged.\n- Logits are identical at -t 1/8/16 on every CPU.\nRuns on the EPYC 9655 (Zen 5 has AVX-512 VNNI); no GPU.\nValue: a deterministic, byte-exact VNNI Q8_0 GEMM reference for the CPU lane (INF-70 CPU-FA work, Chain-series CPU decode). The 16x16 vpdpbusd tile and the one-float-step-per-block reduction are worth diffing against ggml's AVX-512 VNNI Q8_0 path. It does not beat llama.cpp at 16T, so treat it as a correctness/determinism reference, not a speed target.",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P7",
   "reason": "Item 5: byte-exactness test on the Zen 5 host; kernel not ported."
  },
  {
   "seq": 7,
   "stage": 1,
   "verbatim": "**6. Perence by PCIFIC** (business.pcific.ai/blogs/perence; operator-requested via @selzer25 thread, 2026-12-05; see INLINE SOURCE 2). A closed-source Rust host plus sm_120a CUDA engine for Qwen4-35B-A3B-NVFP4 on one RTX 5090. It uses a 5-layer FP8 parallel block drafter at T=0.2 with lossless stochastic verification.\nReported progression over 24 iterations:\n- V1-V7: 198.3 -> 372.3 tok/s from zero-spill kernels, fused MoE preludes and split-KV FP8 attention.\n- V8-V12: 467.4 -> 544.3 tok/s; lm_head reaches 93.8% of GDDR7 peak (160.6 us) via L2 pinning of hot SSM state, hardware PDL and on-GPU verification.\n- V20: B=8 verify under 5 ms via a parallel-router zero-barrier MoE.\n- V21.1: fused Hyper-Connections (~80 fewer launches).\n- V24: 1,082.9 tok/s effective end-to-end (1,246.7 raw), 4.96 ms 40-layer B=8 verify and 397.2 us drafter block; C=16 gives 1,439.1 tok/s aggregate with 21.55 ms p95 ITL.\n- Cold-L2 profiling showed FP8 drafter weights beat 4-bit once the 40-layer verify has swept L2.\nBlackwell/NVFP4 only; does not run on gfx90a.\n(Specifically: one unbroken graph replay per decode step (HIP graphs on gfx90a; your Wave 31 diagnosis shows reuse breaking when the active slot count changes, and lone-straggler promotion to the single-stream graph is the Perence answer); fused HC (~80 fewer launches, compare W31C); keeping recurrent GDN state cache-resident (MI210 L2 is 8 MB, so test whether 30 GDN layers' state fits); a drafter-precision choice made under cold-cache conditions (Q8_0 vs Q4 drafter on gfx90a); mmap + 2 MiB hugepage warm-up of the PLE/n-gram table on the EPYC host, NUMA-aware under NPS4.)\nValue: INF-50 DFlash2 drafter precision, the HIP-graph reuse follow-up after Wave 31, and PLE residency on the CPU lane.\nExtract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules. Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P2",
   "reason": "Item 6: slot-count tail probe and keyed-cache design; drafter precision and hugepage warm-up are monitors M3 and M9; state sizing is K3."
  },
  {
   "seq": 8,
   "stage": 1,
   "verbatim": "**7. tqLLM** (github.com/turbo-tan/tqllm; operator-requested via @coffeecup2020 post, 2026-12-04, with release-card image). A C++ engine for Qwen models and TurboQuant GGUF on CUDA and Metal, plus native V100 sm_70.\n- 2.0.0 card, one RTX 3090, Qwen4 UD-IQ4_XS, greedy, thinking off: 556.3 tok/s MTP decode at 8K context (2K: 335.1; fresh: 278.0) vs Strata qwen4-opt --spec 2 at 194.4, and stated as 3.21x llama.cpp draft-mtp. Prefill 4,903 tok/s at 8K vs llama.cpp 4,085. V100 decodes 97.3 tok/s Qwen4; M5 Pro MLX 119.7 tok/s MTP.\n- Since then: v2.1.2 adds Qwen4 DFlash2 on Mac (108 tok/s at 4K prompts) and tree verification on CUDA. Release notes mention an experimental Vulkan backend for old AMD consumer cards (out of scope for Instinct).\nCUDA/Metal only; does not run on gfx90a; no CPU path claimed.\n(Specifically: MTP with a +40K draft vocabulary (compare llama.cpp PR #29143's d2t trim); tensor-core QSA prefill at 8K; '--moe-host-mb auto' expert spill policy; a coherence gate per (file, GPU) pair before release, which mirrors your P8/KLD gates.)\nValue: competitor tracking for INF-50 MTP/DFlash2 speed claims on Qwen4; low direct transfer.\nExtract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules. Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P8",
   "reason": "Item 7: draft-vocabulary trim compared with the lane sub-head; context rows A/B. The release-card speed figures are not in the repository."
  },
  {
   "seq": 9,
   "stage": 1,
   "verbatim": "**8. Basalt** (github.com/jesdga95/basalt; operator-requested via @mingzi206 post, 2026-12-05). A local LLM engine for NVIDIA Blackwell sm_120/121 only (CUDA 13; Linux x64 needs AVX2, GB10 Arm64). It has NVFP4 packs, MTP/DFlash2/DSpark drafters, MoE experts resident in system RAM, an OpenAI/Anthropic API and a 'qwen4exp' build target; Qwen4 reads video. The post relays r/LocalLLaMA claims for Qwen4: 298.6 tok/s on a 16 GB RTX 5070 Ti (131K) vs llama.cpp 48-73, and 460-510 tok/s daily chat on an RTX 5090 (66K), up to 1,142 structured and 844.6 peak. A single 46.2 GB pack bundles NVFP4, vision, MTP and DFlash2. Perence's author cites Basalt at 1,080 tok/s single-stream and 5,581 tok/s across 32 streams. None of these Qwen4 numbers are in the README. Blackwell only; no gfx90a or CPU-only path.\n(Specifically: experts that do not fit in VRAM kept in host RAM with resident-expert scheduling, and the n-gram table on SSD; batching design behind the 32-stream number if documented in docs/.)\nValue: low; a reference for an MI210 64 GB + 1.13 TB host split if you ever serve a model larger than VRAM.\nExtract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules. Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "K5",
   "reason": "Item 8: low transfer as the operator expected; fixture reporting kept as knowledge, swap policy as monitor M8, engine port declined."
  },
  {
   "seq": 10,
   "stage": 1,
   "verbatim": "**9. Tacit Research, kernel-checked equivalence proofs for agent-optimized machine code** (tacitresearch.com/blog/proved-faster-machine-code/; operator-requested via @nathanrs post quoting @tacit_research, 2026-12-04). An agent rewrites the hottest Arm64 functions of a compiled program and proves a fixed statement in Lean. The statement says that on any call the original handles, the rewrite returns the same results, leaves memory the same and makes the same system calls. Lean's kernel then re-checks the proof against the exact bytes. Crypto code also gets a proved constant-time check, and a loader patches the binary at start only if the build matches. Reported on AWS Graviton4, against the best of several compiler builds: unzip 1.61x (CRC loop switched to the 8-byte CRC instruction after verifying the table), ICU 1.28x, libsignal 1.13x (1.33x average). Ten s2n-bignum routines run 1.04-1.34x; on top of the vendor's own fastest versions it adds a further 1.05-1.06x on five of them. Limits: single thread, no signals, one function at a time, Arm64 Linux only; x86 planned. Not GPU; Arm64 only for now.\n(Specifically: a fixed, pre-declared acceptance statement independent of the agent; a simulation-relation proof for loop rewrites with fallback into the original code; byte-pinned loading; these map onto AutoKernel acceptance as bitwise/KLD equivalence gates rather than Lean proofs.)\nValue: AutoKernel / INF-82 AKX acceptance design (pairs with TensorLean, KB intake-3453, and the Dec 5 HIP launch bitwise-equivalence write-up).\nExtract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules. Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P10",
   "reason": "Item 9: pre-declared acceptance file and byte pin; proof tooling declined."
  },
  {
   "seq": 11,
   "stage": 1,
   "verbatim": "**10. nvdriver** (github.com/nvdriver/nvdriver; KB intake-3290 under its old QuixiAI path, now redirected; operator-requested via @cha0tik post, 2026-12-05). A clean-room Rust NVIDIA kernel driver; the post says ~250 PRs were merged in a week, many from Pascal owners. A P40 memory-layout fix, a P4 unload-lock fix and 1080 Ti memory-clock work carried to a 1070 Ti were contributed. CUDA start time on the 1080 Ti went from 8.5 s to 0.3 s via a P100-found fix. NVIDIA only; no MI210/EPYC relevance.\n(Specifically: none expected; at most driver-level startup-latency debugging as a pattern.)\nValue: low; record as a re-encounter on intake-3290.\nExtract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules. Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "context-only",
   "plan_ref": null,
   "reason": "Item 10: recorded as a re-encounter on intake-3290 as asked; no MI210 or EPYC relevance and no action."
  },
  {
   "seq": 12,
   "stage": 1,
   "verbatim": "**11. Apple G13 GPU reverse-engineering** (github.com/dougallj/applegpu, dougallj.github.io/applegpu/docs.html; operator-requested via @mathfournity post, 2026-12-05). Dougall Johnson's reverse-engineered documentation of the M1/A14 GPU ISA: register model, variable-length encoding and execution, plus a Python assembler, disassembler, emulator and a Metal compiler-explorer script. Apple only; no gfx90a/EPYC path.\n(Specifically: none directly; the method of documenting an ISA from a disassembler plus emulator is a template for reading gfx90a ISA dumps in AutoKernel.)\nValue: low; reference only.\nExtract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules. Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "context-only",
   "plan_ref": null,
   "reason": "Item 11: reference only as the operator stated; entries intake-3586 and intake-3587 kept short and not dived."
  },
  {
   "seq": 13,
   "stage": 1,
   "verbatim": "**12. Forge v0.1.0** (github.com/0xtlt/forge; operator-requested via @zeroxtlt post, 2026-12-05; self-reply links forge.prismsdk.dev). A drop-in Cargo replacement with a Rust-native compiler backend (no LLVM) and a content-addressed build store shared across git worktrees. Author claims: 42x faster builds across worktrees, 3.1x less CPU on cold builds, 20-52% smaller binaries, 18+ cross targets with bundled rust-lld, rustc compiled in 72 s (89 MB vs 232 MB). Replies report failures building some crates (e.g. rust-skia). Not inference-related; CPU build tooling only.\nValue: none for inference; low priority, kept because the operator requested it.",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "context-only",
   "plan_ref": null,
   "reason": "Item 12: build tooling with no inference use; entry intake-3588 kept short and not dived, as the operator asked."
  },
  {
   "seq": 14,
   "stage": 1,
   "verbatim": "**13. QuantForge (arxiv.org/abs/2609.34680), CHALICE (arxiv.org/abs/2612.04850) and CANN Bench 2 (arxiv.org/abs/2612.04382).**\n- QuantForge: LLM program search over multi-stage MXFP4 W4A4 PTQ, guided by a paired BF16 twin with local counterfactual controls. Seeded from GPTQ, it finds HiRes, which has the lowest C4 perplexity and mean degradation on all 7 models (3B-32B), -41% on Qwen3-32B vs WUSH. It hits the held-out target 6/8 vs 3/8 seeds against reflection memory.\n- CHALICE: jointly optimizes FP4 codes, stored scales and the global multiplier under one frozen quadratic layer-output objective. Perplexity is within 0.09 of the best baseline in 8 of 10 blocks, with up to +2.6 AIME25 on Qwen3.5-9B NVFP4; the ablation takes WikiText-2 perplexity from 9.28 to 8.81.\n- CANN Bench 2: 60 Ascend operators (21 new, including sparse attention, low-precision quant and stateful fused kernels). Each has 20 public and 80 hidden cases, scored against analytical time anchors on 910C/950. The evaluator restricts built-in kernel calls and rotates input addresses during timing to stop reward hacking.\nFP4/MXFP4 and Ascend do not run on gfx90a.\n(Specifically: a paired full-precision twin with per-stage residual remeasurement as the search signal for GGUF recipe search; joint code+scale optimization with an exact incremental verifier, applicable to Q4_K/IQ4 block scales; anti-reward-hacking timing rules (address rotation, banned library calls, hidden cases) for AutoKernel scoring.)\nValue: INF-80 GGUF-RECIPE work and INF-82 AutoKernel evaluation hygiene.\nExtract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules. Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P6",
   "reason": "Item 13: twin-signal proxy and one-tensor refit for recipe search; the anti-reward-hacking rules are P10 boxes."
  },
  {
   "seq": 15,
   "stage": 1,
   "verbatim": "**14. llama.cpp PR #33778, qwen4exp MTP hidden norm over the full hc*n_embd width** (github.com/ggml-org/llama.cpp/pull/33778, merged 2026-12-05 07:45 UTC). The MTP pre-FC hidden norm (nextn.hnorm) had been applied per HC stream with gammas reshaped to [n_embd, hc]. vLLM and SGLang apply one RMSNorm over the whole hc*n_embd residual (HF transformers matches the old behaviour; the issue's BF16 eval favours the global norm). The GGUF already stores the weight 1D, so no re-conversion is needed. Target output is unchanged. Reported with Qwen4-35B-A3B Q4_K_M and draft-mtp depth 3 on GB10: draft acceptance on code copy/edit 66.8% -> 73.2%, mixed chat 46.0% -> 47.5%; depth 1 is unchanged. Model-level fix, backend-agnostic: applies on gfx90a and EPYC.\nValue: INF-50 MTP lanes on Qwen4 (CPU Chain 83 MTP d=2, any GPU MTP depth >= 2). Check whether the fork's qwen4exp has it before trusting MTP acceptance numbers, and re-measure acceptance at d=2/3.",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P9",
   "reason": "Item 14: presence check and paired acceptance A/B at depth 3 on both devices."
  },
  {
   "seq": 16,
   "stage": 1,
   "verbatim": "**15. llama.cpp PR #29143, d2t draft-vocabulary trim for MTP on qwen35/qwen35moe** (github.com/ggml-org/llama.cpp/pull/29143, merged 2026-12-05). The MTP head can use a trimmed draft vocabulary through a d2t map, cutting the lm_head cost of each draft step (no numbers in the merge text). Backend-agnostic.\nValue: INF-50 MTP on the Qwen3.6 family; lm_head was 390.7 us/token in the Wave 31 profile, so a trimmed draft head matters at depth >= 2.",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P8",
   "reason": "Item 15: lm_head share bounds the value of a trimmed head before any conversion work."
  },
  {
   "seq": 17,
   "stage": 1,
   "verbatim": "**16. Looped Qwen4-35B-A3B and the rebuttal** (blog.tiltastech.com/projects/looped-qwen4-35b-recurrent-depth/, huggingface.co/sliderforthewin/Looped-Qwen4-35B-A3B, github.com/jasontitus/loopedqwen [KB intake-3122], huggingface.co/datasets/akhilaaa3/qwen4-35b-looped-vs-stock-eval, arxiv.org/abs/2605.23872 [KB intake-1269], huggingface.co/0xBakeer/Loop4-HC-v3.0-Qwen4-35B-A3B; operator-requested via @NFT_Chen post 2026-12-05 quoting his own Strata 0.2.27 loop post, @Akhila_988 post 2026-12-05 and @AgentSparko post 2026-12-05 quoting @0xBakeer).\n- Tiltas: L12..27 looped T=3 with a 22.8 MB zero-LoRA sidecar (4-stream HC workspace entry plus 4 QSA cross-pass mixers at L15/19/23/27; base weights untouched). Reports LiveCodeBench v6 48.3 -> 66.7% (60 problems, +14/-3), AIME24 86.7 -> 93.3, AIME25 86.7 -> 90.0 with 13.9% fewer tokens, BFCL 90.0 -> 93.3, and an 8-suite macro of 75.4 -> 81.1 (561 -> 585 of 681). The H100 vLLM runtime does 1,120-1,360 tok/s at T=3.\n- Rebuttal dataset: 475 problems per arm (AIME24/25 avg@5 plus all 175 LCB v6) with vLLM, 1x H100, temperature 0.6. Results: 368 vs 368 solved (77.47% each, +22/-22), 2.06x slower. AIME24 89.33 -> 89.33, AIME25 89.33 -> 85.33 (p = 0.18), LCB 57.14 -> 60.57 (p = 0.26). Released gates pass ~98.5% (entry) and ~99.9% (QSA mixers) of the hidden state through the residual. The 60-problem run-to-run spread is 6-12 problems.\n- Loop4-HC v3.0: 17.41M-parameter zero-LoRA depth-attention sidecar (34.82 MB BF16) via a vllm-loop4hc plugin (needs --trust-remote-code). On the 681-problem suite: 81.02% (uniform T=3) vs stock 80.3%. Greedy: GPQA no-think 43.9 -> 51.0, BBH 63.5 -> 68.5. But LCB v6 is 66.67 -> 61.67, HumanEval+ 83.5 -> 80.5 and IFEval 58.5 -> 54.0 on its own card. Stock LCB v6 differs between the two model cards (48.3% vs 66.67%).\n- Strata 0.2.27/0.2.28 ships an optional 'Loop (2 steps)' setting for Qwen4 (github.com/Niko1221/Strata, KB intake-1934). The post claims '15-20% quality' without a benchmark.\nNot GGUF/llama.cpp-ready; vLLM plugin, sushi (Zig) or MLX runtimes only.\nValue: test-time-compute lane, mainly as an eval-rigor case. Gains measured on 60-problem slices at temperature > 0 are inside run-to-run noise, so require n >= 400 and paired tests before any adoption. Do not port the loop to the fork unless an independent large-n replication appears.",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P11",
   "reason": "Item 16: adoption rule with n >= 400 paired items; loop port stays monitor M3."
  },
  {
   "seq": 18,
   "stage": 1,
   "verbatim": "**17. Mubit n-gram memory edit for Qwen4** (huggingface.co/MubitLabs/Mubit-Qwen4-35B-A3B-NGram-Memory-512; operator-requested via @rS_alonewolf post, 2026-12-05, plus his self-reply). It writes 512 novel enterprise CVE/policy facts into Qwen4's n-gram (PLE) table via a 9.74 MB sparse patch (safetensors, no pickle, trust_remote_code False). Reported on 1x H200 in BF16:\n- k=512: 100.0% canonical recall, 90.5% unseen-rephrase recall, 6/6 retention, off-topic KL median 0.00475 / p95 0.0313, 0 collisions. Standard additive weight editing: 68.4% / 25.4% / 2/6.\n- Selective 50-fact unlearning: 0.25 ms with 0 drift on the 462 retained facts, vs 94,107.8 ms for the baseline.\n- Author reply: the 100% figure also partially edits shared experts in the last 4 layers; the n-gram table alone gives 92% recall, 6/6 retention and 0.31 ms deletion.\nBF16 transformers only (56.8B params incl. table, 113.65 GB).\nValue: MemRL / knowledge-refresh lane (epyc-orchestrator memory) on the Qwen4 slot. The PLE table is already a host-resident lookup in your stack, so a GGUF-side patch loader is plausible. Needs an independent check that general ability really holds (the 6/6 retention suite is small).",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P14",
   "reason": "Item 17: overlay loader with the independent ability check the operator asked for; recall check in M6."
  },
  {
   "seq": 19,
   "stage": 1,
   "verbatim": "**18. HF Harness Leaderboard, Qwen4-35B-A3B across 20 harnesses** (huggingface.co/spaces/joelniklaus/harness-leaderboard; public bucket results/index.json; operator-requested via @bebuu_ai post, 2026-12-05, relaying @joelniklaus 2026-12-05 01:39 UTC). Qwen4-35B-A3B-FP8 at high reasoning effort ran 198 tasks (Terminal-Bench 2.1 with 87 tasks, DeepSWE with 111 offline), three attempts each, with a cheating-counts-as-fail rule enforced by atif-scan. Per-harness macro resolve rates from the index:\n- Claude Code 62.1% (DeepSWE 60.96, TB2.1 63.22) and OpenHands SDK 62.0%.\n- Pi 53.75% and Mistral Vibe 48.3% (TB2.1 44.06).\nMistral Vibe hardcodes temperature 0.2, at which Qwen4 reasons inside one reply until timeout. 16 of 20 harnesses are within noise of the leader. Rank correlation of Qwen4's harness order with the other models is 0.05 (others 0.29-0.59).\nValue: orchestrator harness and sampling defaults for the Qwen4 slot (EV lanes, AutoPilot). Measure your own harness on Qwen4 rather than inheriting Qwen3.6 rankings, and never ship temperature below ~0.6 for Qwen4 reasoning (see INLINE SOURCE 1).",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P12",
   "reason": "Item 18: our own harness and sampler measurement on Qwen4."
  },
  {
   "seq": 20,
   "stage": 1,
   "verbatim": "**19. Qwen4 sampling recommendations** (INLINE SOURCE 1; operator-requested via @AestherML post, 2026-12-04). Opinion, no measurements: temperature 0.6-1.0, top_p 0.95, top_k 20, min_p 0.05-0.15 (not 0); the author's own settings are T 0.6, min_p 0.15 and DRY 1.\nValue: a default to A/B in the orchestrator's Qwen4 sampler config against the harness-board low-temperature failure; record as author claims.",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P12",
   "reason": "Item 19: sampler A/B includes the min_p arms; the post is opinion and the official card recommends min_p 0."
  },
  {
   "seq": 21,
   "stage": 1,
   "verbatim": "**20. KV^2, a self-refining KV cache** (arxiv.org/abs/2610.03198). Query-agnostic KV compression for reused prefixes: a lightweight proxy scorer picks informative tokens, and only that subset is reprocessed to compute final eviction scores. Reported: on RULER 16K at a 2% budget, Qwen3-8B beats the next-best baseline by more than 40 points. It is best on LongBench at 2-5% budgets (still ahead at 10%), with lower compression runtime and peak memory than full-context reconstruction. Code released. Algorithmic; runs on any backend including the EPYC CPU.\nValue: KV compaction and prefix reuse (kv-cache-program); a candidate scorer for compacting long agent prefixes before reuse. Only 10 of Qwen4's 40 layers hold KV, so check the gain per byte.",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P13",
   "reason": "Item 20: KV2 is dense-only, so the replay uses the recurrent-aware scorer its dive surfaced; KV2 kept as monitor M10."
  },
  {
   "seq": 22,
   "stage": 1,
   "verbatim": "**21. JS^2, joint scheduling and speculative decoding for agentic serving** (arxiv.org/abs/2611.38629). Measurements show the bottleneck moves from decode latency at low concurrency to queueing at high concurrency, where speculation can hurt. JS^2 prioritizes jobs with fewer remaining LLM requests (estimated from plans, prompt state and trajectory matching). It switches between SD and non-SD paths per iteration using separate CUDA graphs and picks SD by load from offline profiles. Reported on vLLM and SGLang (3 LLMs, 4 workloads, 2 GPU platforms, 2 traces): up to 2.10x average job completion time vs the best baselines, at comparable tail latency and throughput. CUDA implementation; the policy is backend-agnostic.\nValue: the orchestrator's routing/escalation and MTP/DFlash on/off policy at np=4/8. Graph-per-mode capture is directly relevant to the Wave 31 HIP-graph reuse break.",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P3",
   "reason": "Item 21: on/off curve over np; graph-per-mode keying is the P2 design box; scheduler declined at np <= 8."
  },
  {
   "seq": 23,
   "stage": 1,
   "verbatim": "**22. DStreamer (arxiv.org/abs/2612.04814) and Spancast (arxiv.org/abs/2612.05048).**\n- DStreamer: a lossless single-pass diffusion in-model drafter that reuses the target's KV (no separate draft KV cache). It is warm-started by consistency distillation, then trained with an acceptance-aligned RL objective. It beats DFlash and EAGLE-3 across concurrency 64-1024, with up to 3.8x aggregate throughput over autoregressive decoding at matched per-request rate. DStreamer++ gives 1.93-2.15x end-to-end RLVR speedup on Qwen3-4B/8B/14B (8xH100).\n- Spancast: a non-Transformer, code-native drafter (Grouped State Channel recurrence, Null-Key Attention) with masked parallel tree decoding. It claims longer acceptance than learned and retrieval baselines, lower ITL and zero-shot transfer to unseen targets; no numbers in the abstract.\nValue: INF-50 DFlash2 at batch (shared KV removes the draft-cache cost that grows with np x ctx). Spancast is relevant to code-heavy agent traffic; read for its acceptance numbers before any work.",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "planned",
   "plan_ref": "P4",
   "reason": "Item 22: draft-KV share is part of the kv receipt; lane draft cache is small, so shared-KV drafting stays monitor M3 with Spancast."
  },
  {
   "seq": 24,
   "stage": 1,
   "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "context-only",
   "plan_ref": null,
   "reason": "Followed: every recommended dive and expansion was accepted across four Stage-2 waves; sources surfaced after the fourth wave were declined and recorded."
  },
  {
   "seq": 25,
   "stage": 1,
   "verbatim": "With autonomously until the stage 3 plan is ready for me to review",
   "ts": "2026-12-06T10:09:20.362896Z",
   "disposition": "context-only",
   "plan_ref": null,
   "reason": "Followed: ran without stopping through Stage 2 and stopped at this plan for review; no handoff or index-row writes were made."
  },
  {
   "seq": 26,
   "stage": 1,
   "verbatim": "Scope: Dec 5 morning brief. The operator requested 8 X posts. Their external sources are on the command line: TensorLean (KB intake-3453), nvdriver PR #476 (parent KB intake-3290), the Inkling-2-Mini Codex harness adapter plus the HF harness-adapters blog (KB intake-3235, linked as the operator asked), the vLLM Qwen4 blog that holds the PDL schematic, MoE Expert Correction, Fujitsu PHOTON, Constellation/Plato's Key, and the Qwen4 harness-adapter live space. Two threads carry substantive original detail that no static page holds, so they are distilled below as inline sources. Watched account @superalesha contributed llm.asm (KB intake-3057/3058, flagged as a new version: Qwen4 bare-metal engine plus a CPU determinism fix). The operator asked two explicit questions: whether to build harness adapters in-house (answered in note 12) and how to use the PDL schematic on the epyc-root kernel dashboard (answered in note 1).",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "P15",
   "reason": "[Dec 5 ledger seq 1] Both explicit questions answered in Part A (note 12 via P15, note 1 via P16); every other brief item routed to P17-P19, M11-M18 or K7-K9."
  },
  {
   "seq": 27,
   "stage": 1,
   "verbatim": "1. vLLM Qwen4-35B-A3B day-0 blog and recipe (vllm.ai/blog/2026-12-04-qwen4-35b-a3b, recipes.vllm.ai/Qwen/Qwen4-35B-A3B; operator-requested via @gaunernst post, 2026-12-04; see inline source 2). Reported results:\n   - One B300 at FP8: 514 tok/s per request at c=1 (P50 TPOT 1.91 ms) and 336 at c=4; MTP-3 accepts 2.25 tokens/step.\n   - The 20B N-gram table sits in pinned host memory, gathered on a side stream during the preceding layer (20.5 GB if it were on the GPU).\n   - Top-k/top-p masks are vocab-split across SMs for exact MTP verify, and MTP draft steps 2–3 replay as one CUDA graph.\n   - Batch-invariant RL gives 0/682,536 mismatches at 92.7% of rollout throughput (97.8% token divergence with it off).\n   Hardware: ROCm support is MI350X/MI355X only (AITER/FlyDSL, --monokernel), not gfx90a; PDL is NVIDIA-only.\n   Operator ask: evaluate Figure 3 ('PDL on the gated-residual chain', before/after kernel timeline with launch gaps, prologue overlap, three resident kernels, 'saved' delta) as a visualization for the epyc-root kernel dashboard. The proposal: add an optional chain_timeline (before/after kernel, start_us, dur_us, prologue_us per decode token or MoE block, exported from existing rocprofv3 receipts) to the levers in dashboard/static/amd-ai-lab/data/catalog.json, and render it as a static SVG strip in the Kernel Breakthrough Ledger, starting with launch-count levers (Wave 16A piggyback GEMV, 23-op MoE mega-fusion, R1 O(N) launches).\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: prologue/weight-load hoisting ahead of the dependency point via fusion or stream overlap on gfx90a in place of PDL; host-memory PLE gather overlapped with the previous layer for the Qwen4 MI210 lane; vocab-split exact top-k/top-p masking for MTP verify on wave64.)\n   Value: INF-65 kernel champion (launch overhead at 3B active), the Qwen4 MI210 PLE lane, INF-50 MTP verify, and dashboard communication of fusion levers.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "P16",
   "reason": "[Dec 5 ledger seq 2] Figure 3 reused for visual form only in AMD-AI-LAB-CHAIN-TIMELINE-1; ROCm 6.2 has no PDL equivalent, so the gfx90a route is fusion/persistent prefetch (QWEN4-HC-CHAIN-FUSION-SIZING-1 in P19); vocab-split sampling replaced by the CPU sampler timing because served verify sampling runs on the CPU."
  },
  {
   "seq": 28,
   "stage": 1,
   "verbatim": "2. MoE Expert Correction (github.com/USMorgan14/moe-expert-correction; operator-requested via @swarogan post, 2026-12-04). A llama.cpp Vulkan patch: 2-bit experts on the GPU, with the CPU recomputing the router's top-3 experts per layer at Q4 and swapping results via shared memory (25 ms fallback, next-layer expert prefetch). Reported on Qwen3.5-35B-A3B, Arc B580 12 GB, i7-10700K:\n   - Speed and quality: Q4_K_M offload 29 tok/s; pure 2-bit 76 tok/s (KL 0.064); 2 corrections 67 tok/s (KL 0.026); 3 corrections (default) 60 tok/s (KL 0.020, 94.8% top-1 agreement with Q4_K_M).\n   - MMLU-Pro (1,400 questions): Q4_K_M 78.1%, 2-bit 76.2%, corrected 75.9%, corrected + exact prompts 76.9% (author: within noise).\n   - After an 18K-token prompt, the default still decodes about 46 tok/s.\n   Hardware: Windows/Vulkan only; does NOT run on gfx90a as is.\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: an IQ2 expert copy resident on the MI210 with Q8_0 top-k expert corrections computed on the EPYC under NPS4 and merged before the next layer; whether PCIe Gen4 latency plus a fallback timeout keeps decode GPU-bound; gate on KLD vs Q8_0.)\n   Value: a hybrid MI210+EPYC path for MoE models larger than 64 GB (DS41 INF-77, Qwen4 Q8_0 without PLE offload); KLD gates.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "P19",
   "reason": "[Dec 5 ledger seq 3] MoE Expert Correction reduced to a CPU-only top-r KLD probe (MOE-TOPR-CORRECTION-KLD-PROBE-1); target A3B models already fit the MI210 at Q8_0 and DS41F has no fitting resident low-bit base, so the hybrid hand-off work is monitor M12."
  },
  {
   "seq": 29,
   "stage": 1,
   "verbatim": "3. llm.asm Qwen4 bare-metal engine (github.com/alesha-pro/llm.asm; commit ea7512b; PR #134; KB intake-3057/3058, flagged as a new version; watched: @superalesha post 2026-12-04 17:34 UTC). A UEFI Ring-0 NASM OS with hand-assembled SM86 SASS (26,641 slots) running Qwen4-35B-A3B UD-IQ4_XS with an 11 GiB PLE table streamed via EFI block I/O:\n   - 145–150 tok/s (peak 153.5, MTP K=1) with 64K FP16 KV in 22,398/24,576 MiB on one RTX 3090.\n   - 134.8 tok/s at 12.2K context; ea7512b (batch 1–4 split-K attention stripes, MTP verify pool rebake past position 512, batch-2 GEMV) took 79.8 tok/s at 10.1K to 121.7 at 11.3K (+52.5%).\n   - PR #134 (merged 2026-12-05): AVX2 Q8_0/Q4 dot products convert each 32-value block's exact integer sum once and fuse it into one of four FP32 accumulators, so output is byte-identical at any thread count.\n   Hardware: the GPU engine is NVIDIA SM86 only; the AVX2 path runs on Zen 5.\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: the #134 fixed-order block accumulation in AVX-512 Q8_0/Q4 GEMV for thread-count-invariant bytes, and whether split-K stripes for MTP verify at multi-K context transfer to Qwen4 QSA on gfx90a.)\n   Value: INF-70 CPU decode roofline and bit-exact receipt gates; the Qwen4 MTP verify path on MI210; KLD gates.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "P18",
   "reason": "[Dec 5 ledger seq 4] llm.asm #134's causal claim overturned; the real CPU thread-count dependence is FA split-KV, probed by CPU-LOGIT-HASH-DETERMINISM-PROBE-1 with a gated nth-invariant prototype; split-K verify stripes need no port (K8)."
  },
  {
   "seq": 30,
   "stage": 1,
   "verbatim": "4. TensorLean (arxiv.org/abs/2612.05654, github.com/TensorLean/TensorLean; KB intake-3453; operator-requested via @_JellyMush_ thread, 2026-12-04). This updates the Dec 4 entry.\n   - Coverage: 2,078 kernel instances across all 143 kernels in FA-2/3/4, DeepGEMM and Liger; 1,180 proved correct; 72 bugs reported.\n   - Bug status (author reply): 16 fixes merged, 45 with PRs awaiting review, 11 recently filed.\n   - Detection: 89/91 real bugs across 16 libraries vs 52/91 for CUDA Sanitizer.\n   - Effort: manual spec effort 0.1–0.5x of source; Lean 4 proofs over 30.8K lines of PTX semantics.\n   Hardware: PTX/NVIDIA only; not gfx90a.\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: which of the shared-code bug classes (30/66 hit shared or duplicated code) have HIP analogues in the fork's fused kernels.)\n   Value: INF-82 AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 and AutoKernel correctness gates.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "P18",
   "reason": "[Dec 5 ledger seq 5] TensorLean repo triggers and Racer/Dirigo canaries fold into AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1; the author bug-status counts were not found in any source and are not cited."
  },
  {
   "seq": 31,
   "stage": 1,
   "verbatim": "5. nvdriver PR #476 (github.com/QuixiAI/nvdriver/pull/476; parent repo KB intake-3290; operator-requested via @cha0tik thread, 2026-12-03, with correction self-reply 2026-12-04).\n   - Results: GP102 GDDR5X memory retraining in an open Rust driver took the memory clock from 405 MHz to 5,505 MHz; bandwidth 30 -> 425 GB/s; Qwen2.5-7B 5.2 -> 51.5 tok/s; Qwen2.5-14B 2.7 -> 27.4 tok/s; 0 bit errors in a 5-minute 10 GB soak.\n   - Method: replaying mmiotrace-recorded SEQ scripts plus four cold-boot register states, with fail-closed restore and board guards (GP102 strap 0 only).\n   - Hardware: Pascal only.\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: nothing in the kernel path transfers; only the record/replay plus fail-closed guard methodology, as a pattern.)\n   Value: low; context for INF-88 upstream and driver-level work only.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "context-only",
   "plan_ref": null,
   "reason": "[Dec 5 ledger seq 6] nvdriver PR #476 is relevance low (the operator's own note says nothing in the kernel path transfers); not dived; entry declined with no figure cited."
  },
  {
   "seq": 32,
   "stage": 1,
   "verbatim": "6. llama.cpp PR #33702 (qwen4exp MTP eh_proj as one matmul, release b13004, 2026-12-05). The MTP eh_proj input [2*n_embd, hc, n_tokens] previously ran as n_tokens matmuls each reading the whole weight; now it is one 2D matmul. Decode speed and acceptance are reported unchanged, with identical text; test-llama-archs passes on CPU. Hardware: shared ggml-cuda code that HIP compiles, so it applies to gfx90a on rebase. Value: Qwen4 MTP multi-token verify on MI210 (INF-50) and the fork rebase delta.\n\nINFERENCE SYSTEMS / HARNESS / POST-TRAINING",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "P19",
   "reason": "[Dec 5 ledger seq 7] PR #33702 is model-graph code in qwen4exp.cpp only (not shared ggml-cuda) and is absent from all our branches; forward-ported by QWEN4-MTP-EHPROJ-PR33702-PORT-1."
  },
  {
   "seq": 33,
   "stage": 1,
   "verbatim": "7. Inkling-2-Mini Codex harness adapter (huggingface.co/harness-hub/Inkling-2-Mini-codex-adapted, collection inkling-2-mini-harness-adapters; operator-requested via @yb2698 post, 2026-12-03).\n   - SWE-bench Pro hard 51: pass@3 66.0% -> 74.0% (+8.0 ± 12.3), avg@3 46.7% -> 60.7%.\n   - Per commonly solved task: reasoning tokens -42%, output tokens -33%, tool calls -16%, minutes -22%.\n   - TB 2.1: pass@3 64.6% -> 65.8%, reasoning -50%.\n   - Recipe: AsyncGRPO LoRA r=32 on q/k/v/o, 989 UltraTerminals tasks, reward plus tool-efficiency bonus and length penalty; 200 steps on 4x B300 (vLLM on 2, trainer on 2) at about 7 min/step; Apache-2.0.\n   Value: harness-program; the token-economy evidence for adapters.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "P15",
   "reason": "[Dec 5 ledger seq 8] Inkling Codex adapter numbers verified with narrowings (pass@3 CI crosses zero; efficiency figures on commonly solved tasks only); its GGUF artifacts enter HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1."
  },
  {
   "seq": 34,
   "stage": 1,
   "verbatim": "8. Qwen4-35B-A3B harness adapters (harness-hub-harness-adapters-live.hf.space; inline source 1; operator-requested via @yb2698 thread, 2026-12-04). There are six harnesses at 300 steps each; the early pi checkpoint 100 shows TB 4.1 output tokens per solved task -37% and SWE-bench Pro hard -12%. Value: candidate drop-in adapters for the new Qwen4 slot through the HARNESS-ADAPTER-MERGE-EVAL-1 path (offline merge, no runtime --lora), extended to Qwen4 when released.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "P15",
   "reason": "[Dec 5 ledger seq 9] Qwen4 adapter telemetry verified from the live api/state (100 rollouts/step, pi finished 300 steps); posted progress overturned; adapter release is the M11 trigger; offline merge path stays HARNESS-ADAPTER-MERGE-EVAL-1."
  },
  {
   "seq": 35,
   "stage": 1,
   "verbatim": "9. Harness adapters at scale (huggingface.co/blog/harness-adapters-at-scale; KB intake-3235, with super-adapter intake-3254; the Dec 1 intake the operator asked to link). Training per adapter used 2x B200 (one vLLM, one trainer); 598 cumulative steps, 78,114 samples, 167M trained tokens. Value: the cost baseline for note 12.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "P15",
   "reason": "[Dec 5 ledger seq 10] HF blog totals are the sum of three runs (~199 steps/adapter); used as the cost anchor in the note-12 answer (K7)."
  },
  {
   "seq": 36,
   "stage": 1,
   "verbatim": "10. LFM3-1.7B pi adapter (huggingface.co/harness-hub/LFM3-1.7B-pi; also used by the graphene-root side quest). 150 held-out SmolDataEnvs tasks go from 70.0% to 80.7% (+10.7 ± 6.7) with -37% tool calls; on traj2envs it is 15.0% -> 12.5% (within noise). Training: 400 steps, LoRA r=32 on all linear layers, 2x H200. Value: a small-model template for the in-house pilot.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "P15",
   "reason": "[Dec 5 ledger seq 11] LFM3-1.7B pi result verified (+10.7 +/- 6.7 pp, CI +4.0..+17.4) and used as the pilot effect-size prior and go-rule input."
  },
  {
   "seq": 37,
   "stage": 1,
   "verbatim": "11. local-apple-harness-adapter (github.com/brendanboyle87/local-apple-harness-adapter). A native MLX reimplementation of the recipe on one M4 Max 128 GB: LFM3-1.7B pi adapter at 100/150 vs 72/150 base (+18.67 pp, paired CI +10.27 to +26.97); 42.4% fewer tokens per success; 400 main rollouts on 30 tasks, 45 updates in 7.2 h, 35.5 GiB peak. Value: proof that a local single-box pilot is feasible; the template for note 12.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "P15",
   "reason": "[Dec 5 ledger seq 12] local-apple MLX pilot verified as the cost template (50 groups x 8 rollouts in 7.2 h; 150 held-out tasks); informs the pilot shape."
  },
  {
   "seq": 38,
   "stage": 1,
   "verbatim": "12. Operator question, answered: should epyc-root build harness adapters in-house? Recommendation: adopt HF Qwen4 adapters first, and run a small local pilot before any Qwen4 RL.\n   - Estimates (derived; not from any single source): one Inkling-style step of 16 tasks x 8 rollouts at 8.6k-14.3k output tokens per solved rollout is roughly 1.1-1.8M tokens. At the measured Qwen4 throughput (MI210 np=8 about 201.9 tok/s aggregate, Wrap-Up #37; EPYC + MTP about 56.3 tok/s, Chain 83), that is roughly 1.2-2.5 h of decode per step. 120 steps (the HF author's onset of gains) is about 6-12 days per harness, and 300 steps is about 2-4 weeks.\n   - Constraints:\n     - The Qwen4 BF16 base (111.09 GB) does not fit the 64 GB MI210, so it needs QLoRA with PLE on the host and time-shared rollouts/trainer.\n     - vLLM Qwen4 ROCm is MI350X/MI355X only, so rollouts would use the llama.cpp fork with runtime --lora (about 1,984 extra dispatches/tok per intake-3235).\n     - Rollout/trainer logprob mismatch is a risk (97.8% divergence without batch invariance per the vLLM blog).\n     - UltraTerminal coding_baseline rows are blocked by HARNESS-ULTRATERM-QUARANTINE-1.\n   - Proposed pilot box: HARNESS-ADAPTER-LOCAL-PILOT-1.\n     - Setup: LFM3-1.7B (or a model of 2B or less) on the orchestrator harness, 30 admissible AutoPilot tasks, about 400 rollouts, LoRA r=32 AsyncGRPO; rollouts on EPYC llama.cpp, trainer on the MI210 in PyTorch ROCm; 2-day budget.\n     - Done when: a paired held-out readout of at least 100 tasks (pass@1 with CI; tokens and tool calls per solved task) and a measured seconds-per-step exist.\n     - Go for a Qwen4 own-harness adapter only if the gain is about 10 pp or more and the projected 120 steps take under about 2 weeks.\n   Value: harness-program, context-and-token-economy, HARNESS-ADAPTER-MERGE-EVAL-1, INF-50 (re-measure MTP/DFlash2 acceptance after merge).",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "P15",
   "reason": "[Dec 5 ledger seq 13] Note 12 answered: adopt published adapters first; local pilot re-specified as synchronous GRPO with a preflight; note-12 inputs corrected (rollouts/step, d1k vs d32k throughput, BF16 size, Qwen3.8 dispatch figure); Qwen4 own-harness RL projected at 1-2 months per harness for 120 steps."
  },
  {
   "seq": 39,
   "stage": 1,
   "verbatim": "13. NoteTaker (arxiv.org/abs/2612.06319). A trained 9B notebook model (SFT, then RL with causal credit from later tasks) raises held-out success from 33.6 to 53.8 on 40-task AppWorld/ALFWorld/MiniGrid streams with Qwen3.5-9B solving. It beats prior memory harnesses, and the gains transfer to held-out tools, longer streams and other task models. Value: MemRL / memory-program; follows the P9 raw-log + FTS5 landing.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "M15",
   "reason": "[Dec 5 ledger seq 14] NoteTaker verified with narrowings (separate model per benchmark, about 70 h on 8 H200 each); only the suffix-return advantage is reusable, held as monitor M15."
  },
  {
   "seq": 40,
   "stage": 1,
   "verbatim": "14. Code judges beyond public tests (arxiv.org/abs/2612.05399). 1,450 problems; a judge lifts acceptance from about 74% to 78%. A judge picks an accepted program 87-97% of the time vs 56-67% for uniform choice; the generator rule recovers 61-75% of the judge gain; unfiltered choice loses up to 17.45 pp. Value: eval rigor and LLM-as-judge (EV lanes, AutoPilot selection): filter before judging.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "M17",
   "reason": "[Dec 5 ledger seq 15] Code-judge gains are narrower than stated (public-pass subset, failed prospective joint test); filter-before-judging probe held as monitor M17."
  },
  {
   "seq": 41,
   "stage": 1,
   "verbatim": "15. CARAT (arxiv.org/abs/2612.05757). Token-priced contrast-aware rollout allocation for GRPO: +5.0 to +6.1 average points over GRPO on 1.5B-7B, +1.6 to +2.1 over VIGOR/DUET at matched compute, and GRPO's accuracy reached 2.4-3.0x faster. Value: rollout-cost reduction for the note 12 pilot and EV-RLVR lanes.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "P15",
   "reason": "[Dec 5 ledger seq 16] CARAT and two other allocation methods show gains only at >=128 prompts or G>=8-16; at 30 tasks x 8 the pilot screens out 0/1 base-pass tasks instead (HARNESS-ADAPTER-LOCAL-PILOT-1)."
  },
  {
   "seq": 42,
   "stage": 1,
   "verbatim": "16. Hybrid-Recast (arxiv.org/abs/2612.04818). Qwen3-8B with 17/36 layers converted to Mamba2 using about 15B tokens; retains 97.5% GSM8K / 97.7% MMLU-Redux; cache -35.0% at 1K and -45.7% at 8K tokens; teacher-hidden-state transfer cut the distillation step from 394.8 s to 9.3 s. Value: long-context/KV program; a distillation recipe for local dense models.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "K9",
   "reason": "[Dec 5 ledger seq 17] Hybrid-Recast is PDF-only and stays stage1-unverified; recorded as knowledge-only with no figure cited; the verified retrieval-aware distillation alternative is monitor M13."
  },
  {
   "seq": 43,
   "stage": 1,
   "verbatim": "17. Ark attention routing kernels (arxiv.org/abs/2612.06276, github.com/goombalab/ark). A per-token router chooses between the KV cache and a linear recurrent state. At 400M-2B it is competitive with Transformers and hybrids while storing about 90% and 25-53% less; at 64K the 2B model decodes 1.8x faster than a GLA hybrid and 3.8x faster than FlashAttention-4.\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: whether the router's keep/fold signal can drive KV compaction for existing models without retraining.)\n   Value: kv-cache-program / KV compaction; research-scale only.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "M13",
   "reason": "[Dec 5 ledger seq 18] Ark is trained from scratch with no conversion experiment and an empty repo; only a learned write-time eviction scorer could transfer; held as monitor M13."
  },
  {
   "seq": 44,
   "stage": 1,
   "verbatim": "18. Fujitsu Kozuchi PHOTON (global.fujitsu/en-global/pr/news/2026/12/04-02; operator-requested via @choblin29 post, 2026-12-04). Press release only (no paper or weights). It claims conversion of transformer open-weight models to a hierarchical architecture: 11.4x throughput on Laguna S 2.1 (118B) and 9.3x on Inkling 2 Small (594B) at about 1M-token contexts, on 4 of 8 B300s, 15:1 input/output, 90% KV hit rate. PHOTON 35B A3B geomean is 56.5% vs 37.6% for Gemma 4 26B A4B on 26 Fujitsu-run benchmarks (21/26 wins, up to 8.3x throughput).\n   Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\n   Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n   (Specifically: unknown until a method is published; Fujitsu says it will evaluate PHOTON on its SVE2 MONAKA CPU, which makes CPU-side behaviour worth tracking for EPYC.)\n   Value: watch-only for long-context; low credibility until reproducible.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "M16",
   "reason": "[Dec 5 ledger seq 19] PHOTON December release unreachable (HTTP 429); the July critique shows the headline multiple is throughput per KV GiB from one small cell; watch-only monitor M16."
  },
  {
   "seq": 45,
   "stage": 1,
   "verbatim": "19. Constellation and Plato's Key (github.com/frnsco/constellation, hazyresearch.stanford.edu/blog/2026-11-25-platos-key; operator-requested via @frnscoz thread, 2026-12-03). A zero-gradient closed-form ridge bridge maps frozen V-JEPA 2 / Dasheng-0.6B features into four Layer-0 soft tokens for frozen Qwen3-8B: MSR-VTT R@5 56.0% (shuffled 5.0%), AudioCaps R@5 58.0%; the author says fine detail is lost. Value: INF-79 speech-and-multimodal, as a cheap probe for audio understanding on a text-only local model; low priority.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "planned",
   "plan_ref": "M18",
   "reason": "[Dec 5 ledger seq 20] Constellation numbers are 100-way latent retrieval (chance 5%, n=100, one seed) and come from the Constellation README, not the Hazy blog; CPU probe held as monitor M18."
  },
  {
   "seq": 46,
   "stage": 1,
   "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
   "ts": "2026-12-05T16:02:00Z",
   "disposition": "context-only",
   "plan_ref": null,
   "reason": "[Dec 5 ledger seq 21] Authorisation executed in Stage 2: every recommended dive and expansion ran and four Stage-2b waves completed (cap reached); it authorises no handoff writes, which wait for this plan's approval."
  }
 ],
 "outcome_reviews": {
  "D6-3574-00": {
   "required_outcome": "Per-type MMVQ-vs-MMQ crossover sweep on gfx90a for the types upstream leaves on MMVQ up to ne11=8 (Q8_0, Q4_0/Q4_1 if shipped, IQ4_XS), plus Q4_K as a control, on a clean upstream build at or after fda623a with a temporary forced-route knob.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P1 review gives the gap and conditions. Dive reason: Cheap and gated by existing rebase-after-v12 sequencing (amd-upstream-contribution.md:133-140); do not run before AMD-UP-0 overlap preflight confirms nobody has a gfx90a CDNA2 PR open.",
   "task_refs": [
    {
     "owner": "handoffs/active/kernel-champion-and-promotion.md",
     "task_id": "HIP-MMVQ-MMQ-GFX90A-CROSSOVER-1",
     "task_text": "- [ ] **HIP-MMVQ-MMQ-GFX90A-CROSSOVER-1** [inference] Measure the per-type MMVQ-versus-MMQ crossover on MI210 gfx90a for Q8_0, IQ4_XS and Q4_K at verify widths ne11 = 2..8 with a temporary forced-route switch on the Super-Champion branch (97163a1a5) and on a clean upstream build at or after fda623ac, then confirm end to end at T=4 verify with np=4 and np=8 and re-run the KLD gate on any flipped route.",
     "acceptance": "a JSON receipt holds forced-MMVQ and forced-MMQ timings for 3 types x 7 widths (>=5 ABA repeats, rocm-smi clock and power echo, test-backend-ops MUL_MAT pass on both routes), the end-to-end np=4/np=8 verify tok/s for each flipped route, and the KLD of each flipped route against the unflipped one, with one verdict per type: flip at width N, keep, or no difference above 2x spread. Stop rule: model Qwen3.8-27B Q8_0 and UD-Q4_K_M, Qwen4-35B-A3B Q8_0 · build Super-Champion 97163a1a5 and upstream >= fda623ac · metric per-kernel time (lower) and verify tok/s (higher) · question: at which width does MMQ beat MMVQ per type on gfx90a · effect vs error: upstream reports +25 to +39% on gfx906 at widths 6..8; act only on >= +3% and > 2x run spread · checkpoints: after Q8_0, after IQ4_XS, after Q4_K · stop on answer: a type whose two routes differ by < 2x spread at every width is closed as no-change · futility: stop the end-to-end leg if no type flips in the kernel sweep"
    }
   ]
  },
  "D6-3575-00": {
   "required_outcome": "Measure, on the MI210 with the served q8_0 K / q4_0 V config, the KV byte share and the attention time share of per-token decode and of MTP verify at d64k and d128k (np 1 and np 4) for Qwen3.8-27B and Qwen4-35B-A3B. Take the KV bytes from config arithmetic (attention layers x KV heads x 416 B per token per KV head). Take attention time from rocprof per-kernel time for the FA kernels against total step time.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P4 review gives the gap and conditions. Dive reason: Operator asked to measure KV share before investing; Qwen4 holds KV in only 10 of 40 layers.",
   "task_refs": [
    {
     "owner": "handoffs/active/kv-cache-program.md",
     "task_id": "KV-ATTN-SHARE-RECEIPT-1",
     "task_text": "- [ ] **KV-ATTN-SHARE-RECEIPT-1** [inference] Produce one receipt of KV bytes and attention time as a share of decode and verify on MI210 at d64k and d128k (np 1 and np 4) for Qwen3.8-27B and Qwen4-35B-A3B under the served q8_0 K and q4_0 V cache, including draft-cache bytes and draft-step share for DFlash2 at np 4 and 8.",
     "acceptance": "a JSON receipt gives, per model and depth, KV bytes per token from config arithmetic, KV bytes read per step as a share of HBM bytes read, flash-attention kernel time as a share of step time from rocprof traces, and draft-KV bytes and draft-step share from the server load log and round trace, with the upper bound on decode gain from a 2x smaller KV stated per cell. Stop rule: model Qwen3.8-27B Q8_0, Qwen4-35B-A3B Q8_0 · build Super-Champion 97163a1a5 · metric share of step time and of bytes (descriptive) · question: is KV read cost large enough that a smaller KV format changes decode speed · effect vs error: long-context-program.md records KV reads near 10% of HBM bytes on 27B; kernel-time shares are stable to about 2% across 3 reps · checkpoints: existing traces, then missing cells · stop on answer: attention share < 15% of step time at d128k on both models makes smaller KV a capacity-only question · futility: none"
    }
   ]
  },
  "D6-3575-01": {
   "required_outcome": "Run the Octave PyTorch reference quantizer (vllm/v1/attention/ops/rocm_octave.py @ 678cc6e, Apache-2.0) offline on real K/V dumps from Qwen3.8-27B full-attention layers at 32k-128k. Compare attention-output relative error and next-token KLD (teacher-forced, a few long documents) of octave_k3v3_compact / k3v3 / k3v4 against the production q8_0 K + q4_0 V (Mean KLD 0.001482 recorded at d128k) and q4_0+Hadamard.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P4 review gives the gap and conditions. Dive reason: The blog's quality evidence is one model, one 380k document, partner-authored; the house TQ3 failure makes local evidence mandatory.",
   "task_refs": [
    {
     "owner": "handoffs/active/kv-cache-program.md",
     "task_id": "KV-OCTAVE-OFFLINE-QUALITY-1",
     "task_text": "- [ ] **KV-OCTAVE-OFFLINE-QUALITY-1** [inference] Run the Octave reference quantizer (vLLM PR 59774 at 678cc6e, CPU PyTorch) offline on real K and V dumps from Qwen3.8-27B full-attention layers and compare attention-output error and teacher-forced KLD of the 3-bit and 3/4-bit formats against the served q8_0 K and q4_0 V cache.",
     "acceptance": "a JSON receipt holds per-layer attention-output relative error and next-token KLD for octave k3v3-compact, k3v3 and k3v4 against q8_0 K with q4_0 V on K/V dumped at 32k and 64k from at least 3 held-out long documents, bytes per token per KV head for each format, and a verdict: meets the served-cache KLD at fewer bytes, or does not. Stop rule: model Qwen3.8-27B Q8_0 · build Super-Champion 97163a1a5 · metric KLD vs f16 KV (lower) at equal or fewer bytes · question: does a 3-bit rotated codebook KV meet the served cache quality on our model · effect vs error: served cache mean KLD 0.001482 at d128k; synthetic-data error is 0.19 (3-bit) vs 0.10 (4-bit), so expect 3-bit V to be the weak arm · checkpoints: one layer, then 4 layers, then KLD · stop on answer: any format at or below served KLD with fewer bytes passes · futility: stop if per-layer error of every Octave format exceeds 2x the served cache error on the first 4 layers"
    }
   ]
  },
  "D6-3575-02": {
   "required_outcome": "Port Octave to gfx90a in three changes. (a) Replace each __builtin_amdgcn_mfma_i32_16x16x32_i8 (64-bit operands) with two v_mfma_i32_16x16x16i8 on the 32-bit halves, accumulating into the same C (the code states the k-map is free if K and Q share it). Alternatively use one fp16 16x16x16 MFMA with K bytes as 1152-biased fp16 and debias by the sum of q. (b) Replace the decode's fp16-denormal V widening with the...",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: the offline quality check passes at fewer bytes and the share receipt shows attention at or above 15% of step time at d128k, or a served context no longer fits in 64 GB; the row-invariance check is triggered by any multi-slot output mismatch report. The immediate useful step is the measurement pair in the kv packet; a port before those numbers would be built on random-data quality only. Dive reason: Trigger: run only if the measurement actionable shows KV share above about 25% of per-token bytes or capacity binding, AND the offline quality actionable passes the KLD gate. Est 1 engineer-week in vLLM, 3-4 weeks in the fork.",
   "task_refs": []
  },
  "D6-3575-03": {
   "required_outcome": "Record in the FTZ knowledge base that a codebook-to-fp16-denormal widening (Octave MI300 decode) is invalid on gfx90a fp16/bf16 MFMA: inputs below 2^-14 flush to +0. The safe equivalent is the 1024+b normal-range widening. Add that P values in fp16 below 2^-14 also flush, so any bias-correction sum must be FTZ-consistent.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P10 review gives the gap and conditions. Dive reason: House already proved gfx90a fp16 MFMA FTZ (EXL3-MFMA-FP16-ENV-1).",
   "task_refs": [
    {
     "owner": "handoffs/active/autokernel-akx-program.md",
     "task_id": "AKX-FTZ-DENORMAL-RULE-1",
     "task_text": "- [ ] **AKX-FTZ-DENORMAL-RULE-1** [non-inference] Add to the keep-gate review checklist the rule that fp16 and bf16 MFMA and dot instructions on gfx90a flush denormal inputs and outputs to zero, so a kernel must never carry data as fp16 denormals (use a normal-range offset such as 1024+b), citing the PyTorch note and the EXL3 proof.",
     "acceptance": "the checklist section of the handoff carries the rule with both citations and names the Octave decode V widening as the worked example of a blocked port."
    }
   ]
  },
  "D6-3575-04": {
   "required_outcome": "Zen 5 CPU Octave KV decode: vpermb codebook lookup (64 codes per instruction), 3-bit plane unpack by shift/and, vpdpbusd on 128-biased codebook bytes times signed int8 rotated query with a 128*sum(q) debias, and FWHT of q in AVX-512.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: the offline quality check passes at fewer bytes and the share receipt shows attention at or above 15% of step time at d128k, or a served context no longer fits in 64 GB; the row-invariance check is triggered by any multi-slot output mismatch report. The immediate useful step is the measurement pair in the kv packet; a port before those numbers would be built on random-data quality only. Dive reason: Served long-context KV lives on the MI210. The prior EPYC evidence (ikawrakow: TQ3 2.2x slower than q4_0+Hadamard) argues against a CPU codebook path without a fused kernel.",
   "task_refs": []
  },
  "D6-3576-00": {
   "required_outcome": "Download the 4.65 bpw pack (23.4 GB trunk, skip the 41 GB n-gram sidecar) and use its real mixed-K trellis tensors as an EXL3-3a/EXL3-5 fixture: enumerate per-tensor K, record the K histogram by tensor family (shared expert, routed experts, GDN, QSA, MTP).",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P5 review gives the gap and conditions. Dive reason: Header read is cheap and directly grounds GGUF-RECIPE-SEARCH priors; needs host disk and network.",
   "task_refs": [
    {
     "owner": "handoffs/active/quantization-and-low-bit.md",
     "task_id": "EXL3-SAGE-KHIST-FIXTURE-1",
     "task_text": "- [ ] **EXL3-SAGE-KHIST-FIXTURE-1** [non-inference] Read the safetensors headers of the two public SAGE-EXL3 Qwen4-35B-A3B packs (4.65 and 3.27 bpw), record the per-tensor K and codebook by tensor family, and keep the result as a mixed-K fixture for the EXL3 dispatch metadata and as a prior for a GGUF per-tensor type map.",
     "acceptance": "a JSON fixture lists shape, K, codebook and bytes for every trellis tensor of both packs, sums bytes per family (shared expert, routed experts, GDN, QSA, MTP), diffs the two allocations per family, and a test loads the fixture through the EXL3-5 mixed-K metadata path with zero unsupported K values or names the unsupported ones."
    }
   ]
  },
  "D6-3576-01": {
   "required_outcome": "Do not adopt 0.0290 as a gate. Re-measure only if a same-corpus BF16 reference exists: run the pack in the author's CUDA stack is impossible here, so instead compute KLD of our own EXL3 CPU/MI210 decode of this pack against the lane's BF16 base logits on the REFTRACES split.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: a decision to quantize Qwen4 to EXL3 in-house (quantizer port), a same-corpus BF16 reference for the SAGE packs (KLD), the one-tensor refit clearing 3% (scale-search methods), or 20 scored recipe candidates existing (proxy search). The cheap deciding steps are already boxes in the recipe packet and the fixture packet; the rest has no consumer until one of those triggers fires. The quantizer port is not blocked by upstream: it is unfunded until the lane needs its own EXL3 quant. Dive reason: Blocked on REFTRACES base files and a Qwen4 graph in the EXL3 executor.",
   "task_refs": []
  },
  "D6-3577-00": {
   "required_outcome": "Fold the 3.27 bpw pack into the same safetensors-header K-histogram probe as the 4.65 pack and diff the two allocations per tensor family.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P5 review gives the gap and conditions. Dive reason: Same probe as sage465, marginal cost.",
   "task_refs": [
    {
     "owner": "handoffs/active/quantization-and-low-bit.md",
     "task_id": "EXL3-SAGE-KHIST-FIXTURE-1",
     "task_text": "- [ ] **EXL3-SAGE-KHIST-FIXTURE-1** [non-inference] Read the safetensors headers of the two public SAGE-EXL3 Qwen4-35B-A3B packs (4.65 and 3.27 bpw), record the per-tensor K and codebook by tensor family, and keep the result as a mixed-K fixture for the EXL3 dispatch metadata and as a prior for a GGUF per-tensor type map.",
     "acceptance": "a JSON fixture lists shape, K, codebook and bytes for every trellis tensor of both packs, sums bytes per family (shared expert, routed experts, GDN, QSA, MTP), diffs the two allocations per family, and a test loads the fixture through the EXL3-5 mixed-K metadata path with zero unsupported K values or names the unsupported ones."
    }
   ]
  },
  "D6-3578-00": {
   "required_outcome": "Reuse the recipe's bench protocol (3 fixed prompts x 4 repeats, 300 tokens, client-side rate from first to last token) as a template when benchmarking Qwen4 DFlash2 on MI210; it is directly comparable only to the author's rows if the prompts are copied from bench.py.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: a paired large-n result meeting the adoption receipt (loop port); the lm_head or draft-step share receipt showing the drafter above 10% of step time (precision A/B); the context-rows A/B passing (copy-draft diagnostic); agent prompts under 2k tokens becoming a served workload (Spancast); a funded DFlash2 retrain (acceptance-aligned recipe); a Qwen MTP checkpoint with a trimmed head appearing (d2t producer). Each item's deciding measurement is already a box in another packet or depends on an external artifact; none is blocked only by upstream inaction. Dive reason: Only informative when Qwen4 DFlash2 serving is up; no change to the lane's decisions.",
   "task_refs": []
  },
  "D6-3578-01": {
   "required_outcome": "Check whether the 40.96 GB BF16 n-gram table per-token gather cost matters on our host (RAM-resident, 1.13 TB) vs the Dec 4 GGUF PLE (14.1-21.8 GB quantized) path.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: a decision to quantize Qwen4 to EXL3 in-house (quantizer port), a same-corpus BF16 reference for the SAGE packs (KLD), the one-tensor refit clearing 3% (scale-search methods), or 20 scored recipe candidates existing (proxy search). The cheap deciding steps are already boxes in the recipe packet and the fixture packet; the rest has no consumer until one of those triggers fires. The quantizer port is not blocked by upstream: it is unfunded until the lane needs its own EXL3 quant. Dive reason: Author gives no evidence on n-gram precision effect on quality (no ablation), so this is a hypothesis not a finding.",
   "task_refs": []
  },
  "D6-3579-00": {
   "required_outcome": "If a Qwen4 EXL3 recalibration/quantization is ever run, use upstream exllamav3 >= v1.5.0 (HEAD 1a572759) and do NOT apply exl3-fast-quant; record that the argmin off-by-1 is absent in v1.6.7 and HEAD.",
   "review_status": "closed-with-basis",
   "review_basis": "None; recorded in the entry and cited when the related box runs. No execution; documentation at Stage 4 through entry dispositions only. Dive reason: Lane vendors EXL3 decode only (EXL3-3..6); NARIQ-EXL3-FEAS-1 closed BLOCKED; no run is scheduled.",
   "task_refs": []
  },
  "D6-3579-01": {
   "required_outcome": "Scope the wave64 HIP quantizer port (already priced 2-4 agent-days in NARIQ-EXL3-FEAS-1) using upstream quantize_tiles_optimized.cuh as the base, and list the exl3-fast-quant ideas as optional stage-2 deltas: 2/4-bit traceback for K=2..4 and warm-started g_scale.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: a decision to quantize Qwen4 to EXL3 in-house (quantizer port), a same-corpus BF16 reference for the SAGE packs (KLD), the one-tensor refit clearing 3% (scale-search methods), or 20 scored recipe candidates existing (proxy search). The cheap deciding steps are already boxes in the recipe packet and the fixture packet; the rest has no consumer until one of those triggers fires. The quantizer port is not blocked by upstream: it is unfunded until the lane needs its own EXL3 quant. Dive reason: Needs a run/read on the host; no Qwen4 EXL3 arm is boxed; operator trigger absent.",
   "task_refs": []
  },
  "D6-3579-02": {
   "required_outcome": "Check whether the unfixed global torch.manual_seed pattern in upstream quantize_exl3_batch is a real multi-GPU nondeterminism (two-GPU run twice, compare svh/suh).",
   "review_status": "closed-with-basis",
   "review_basis": "the global-seed pattern only matters when one quantization job spans several GPUs; the lane has one MI210 and runs no EXL3 quantizer, so there is nothing to compare Dive reason: Host has no NVIDIA GPU; single-GPU or MI210 runs are not exposed to the race.",
   "task_refs": []
  },
  "D6-3580-00": {
   "required_outcome": "Host byte-exactness probe: for Q8_0 weights of the Q38FN/frontdoor shapes, run the fork's mul_mat (iqk Q8_0 zmm on/off, vec_dot path) at ne11 in {1,2,5,8,16,31,32,64} and nth in {1,24,48,96}, byte-compare each (row, token) output across configurations; additionally diff the iqk Q8_0 zmm kernel's int->float and accumulation order against ggml's vec_dot (block-order 8-lane FMA) to record where the association differs.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P7 review gives the gap and conditions. Dive reason: cheap, answers a standing receipt-validity question; our fork already has the technique so no port is warranted.",
   "task_refs": [
    {
     "owner": "handoffs/active/cpu-decode-roofline-program.md",
     "task_id": "CPU-Q8-BATCH-THREAD-BYTE-EXACT-1",
     "task_text": "- [ ] **CPU-Q8-BATCH-THREAD-BYTE-EXACT-1** [non-inference] Add a test that byte-compares the fork's Q8_0 mul_mat output per row and token across batch widths ne11 in {1,2,5,8,16,31,32,64} and thread counts {1,24,48,96} on the Zen 5 host, with the AVX-512 path on and off, against a scalar fixed-order reference.",
     "acceptance": "the test runs on one Q8_0 weight shape with fixed synthetic inputs and reports, per configuration pair, zero differing bytes or the first differing row and token; the result names whether Q8_0 prefill and verify are batch- and thread-invariant byte for byte on the EPYC 9655."
    }
   ]
  },
  "D6-3580-01": {
   "required_outcome": "Do not port q8r_vnni_range or the A5 order to the fork; keep as a reference. Optionally compile llm.asm on a Zen 5 host and run its prefill at -t 1/8/16 to verify the relayed byte-identity and tok/s on the 9655.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: Qwen4 CPU bring-up showing table gather or page faults above 2% of step time; or the byte-exactness test finding a divergence (then compile llm.asm as the reference). Bring-up has to produce the profile first. Dive reason: Single-ISA fleet, tiny model, no path into the served stack.",
   "task_refs": []
  },
  "D6-3581-00": {
   "required_outcome": "Probe lone-straggler promotion: in the MI210 np=4 and np=8 bursts, log per-step graph reuse and rebuilds as the active slot count falls to 1, and test promoting the last slot to the np1 graph (reuse the np1-captured graph, not a multi-bucket pool).",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P2 review gives the gap and conditions. Dive reason: Slot-count graph break is an open diagnosis in the lane (progress/2026-12/2026-12-05-s1.md:46); N->1 is the cheapest subset that avoids the failed pool design.",
   "task_refs": [
    {
     "owner": "handoffs/active/kernel-champion-and-promotion.md",
     "task_id": "HIP-GRAPH-REUSE-TAIL-PROBE-1",
     "task_text": "- [ ] **HIP-GRAPH-REUSE-TAIL-PROBE-1** [inference] Count HIP graph reuse and rebuilds per decode step in MI210 np=4 and np=8 bursts as the active slot count falls, report the share of wall time spent in steps after the first slot-count change and in steps with exactly one active slot, and test promoting the last active slot to the already-captured np=1 graph.",
     "acceptance": "a JSON receipt lists per-step active slot count, graph reused yes/no and step time for one np=4 and one np=8 burst on Qwen3.8-27B with DFlash2 and on Qwen4-35B-A3B without speculation, gives the wall-time share of post-change steps and of one-slot steps, and records the paired step time of the one-slot tail with and without np=1 graph promotion, with a verdict: promote, key the cache, or close below 5% of wall time. Stop rule: model Qwen3.8-27B Q8_0 + DFlash2 and Qwen4-35B-A3B Q8_0 · build Super-Champion 97163a1a5 · metric step time ms (lower) and rebuild count (lower) · question: how much wall time follows a slot-count change · effect vs error: Wave 31 saw 31.99 to 63.63 ms per step after the break; a share under 5% of burst wall time is not worth a branch · checkpoints: np=4 burst, then np=8 · stop on answer: share < 5% on both closes the box · futility: none beyond two bursts per model"
    }
   ]
  },
  "D6-3581-01": {
   "required_outcome": "Drafter precision A/B measured cold: run the DFlash2/MTP drafter at Q8_0 vs Q4 on gfx90a with the target verify executed immediately before the drafter step, timing the drafter block in us and end-to-end t/s, with drafter weights size vs 8 MB L2 recorded.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: a paired large-n result meeting the adoption receipt (loop port); the lm_head or draft-step share receipt showing the drafter above 10% of step time (precision A/B); the context-rows A/B passing (copy-draft diagnostic); agent prompts under 2k tokens becoming a served workload (Spancast); a funded DFlash2 retrain (acceptance-aligned recipe); a Qwen MTP checkpoint with a trimmed head appearing (d2t producer). Each item's deciding measurement is already a box in another packet or depends on an external artifact; none is blocked only by upstream inaction. Dive reason: Lane already keeps Q8_0 on quality grounds; Perence's finding is an unquantified hypothesis about speed on a 96 MiB-L2 GPU.",
   "task_refs": []
  },
  "D6-3581-02": {
   "required_outcome": "Size the GDN recurrent state for the served Qwen4/Qwen3.6 hybrid models per slot (layers x heads x dk x dv x bytes) and compare with MI210 8 MB L2 and with per-token weight sweep.",
   "review_status": "closed-with-basis",
   "review_basis": "None; recorded in the entry and cited when the related box runs. No execution; documentation at Stage 4 through entry dispositions only. Dive reason: Pure arithmetic; no kernel change until the number is known.",
   "task_refs": []
  },
  "D6-3581-03": {
   "required_outcome": "CPU lane: hugepage warm-up of a read-only n-gram/PLE table (mmap + MADV_HUGEPAGE + background first-touch, NUMA-local under NPS4).",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: Qwen4 CPU bring-up showing table gather or page faults above 2% of step time; or the byte-exactness test finding a divergence (then compile llm.asm as the reference). Bring-up has to produce the profile first. Dive reason: Source of the claim is an unverified thread remark; lane has no PLE table in cpu-decode-roofline-program.md.",
   "task_refs": []
  },
  "D6-3581-04": {
   "required_outcome": "Compare Perence fused HC and parallel-router claims against lane W31C and W31E; no new work.",
   "review_status": "closed-with-basis",
   "review_basis": "None; recorded in the entry and cited when the related box runs. No execution; documentation at Stage 4 through entry dispositions only. Dive reason: Lane already has the technique with measurements; Perence supplies no mechanism detail.",
   "task_refs": []
  },
  "D6-3582-00": {
   "required_outcome": "No separate action; the hugepage warm-up item is folded into the intake-3581 monitor actionable.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: Qwen4 CPU bring-up showing table gather or page faults above 2% of step time; or the byte-exactness test finding a divergence (then compile llm.asm as the reference). Bring-up has to produce the profile first. Dive reason: Unverifiable thread remark.",
   "task_refs": []
  },
  "D6-3583-00": {
   "required_outcome": "Add context-row extension to the lane's draft_vocab_32k sub-head: at each request add the prompt's most recent ~768 tokens and the anchor token to the scored rows (Basalt's DFlash2 head does this; tqLLM subset head alone does not) and re-run the d1k/d32k ABBA that failed at d32k (acc -4.18 pp).",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P8 review gives the gap and conditions. Dive reason: Directly addresses the recorded failure mode (out-of-list tokens at long context) at small code cost; not a duplicate of DRAFT-HEAD-SVD-WIRE, which tested a fixed list and SVD only (speculative-decoding.md:L30-L37 @ 5d731fe).",
   "task_refs": [
    {
     "owner": "handoffs/active/speculative-decoding.md",
     "task_id": "MTP-DRAFTVOCAB-CTXROWS-AB-1",
     "task_text": "- [ ] **MTP-DRAFTVOCAB-CTXROWS-AB-1** [inference] Add the prompt's most recent tokens and the anchor token to the rows scored by the 32k draft-vocabulary sub-head and re-run the d1k and d32k ABBA against the exact head and the plain sub-head.",
     "acceptance": "a JSON receipt holds 4 ABBA blocks at d1k and d32k for exact head, sub-head and sub-head plus context rows on Q38FN with MTP on Zen 5 48T, with acceptance per draft position, tok/s and zero differences in accepted output against the exact arm, and a verdict against the existing +3% keep gate at both depths. Stop rule: model Q38FN UD-IQ4_XS + MTP · build Super-Champion 97163a1a5 · metric tok/s (higher) and acceptance pp · question: do context rows remove the d32k acceptance loss of the sub-head · effect vs error: prior result +14.91% at d1k and -4.44% at d32k with acceptance -4.18 pp; ABBA spread about 1% · checkpoints: d32k first (the failing cell), then d1k · stop on answer: d32k >= +3% over exact with acceptance within 1 pp passes · futility: d32k acceptance still more than 2 pp under exact after 2 blocks stops"
    }
   ]
  },
  "D6-3583-01": {
   "required_outcome": "Add copy-draft-over-MTP-first-draft substitution and record the share of steps using it as an acceptance-by-context diagnostic when measuring MTP at d1k/d8k/d32k, to separate genuine MTP acceptance from copy hits.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: a paired large-n result meeting the adoption receipt (loop port); the lm_head or draft-step share receipt showing the drafter above 10% of step time (precision A/B); the context-rows A/B passing (copy-draft diagnostic); agent prompts under 2k tokens becoming a served workload (Spancast); a funded DFlash2 retrain (acceptance-aligned recipe); a Qwen MTP checkpoint with a trimmed head appearing (d2t producer). Each item's deciding measurement is already a box in another packet or depends on an external artifact; none is blocked only by upstream inaction. Dive reason: Needs the fork's speculative.cpp; lane already has lookup/n-gram work (CAFE and DTREE tracks), so not opened as a new box.",
   "task_refs": []
  },
  "D6-3583-02": {
   "required_outcome": "Adopt the gate pattern: a per-(model file, device) known-answer smoke (five answers incl. an 8.6K needle plus a 4-concurrent check, garbage heuristic) run on MI210 and on CPU before a model_registry.yaml row is marked supported.",
   "review_status": "closed-with-basis",
   "review_basis": "None; recorded in the entry and cited when the related box runs. No execution; documentation at Stage 4 through entry dispositions only. Dive reason: The lane's P8/KLD gates already cover quality; this is a cheap pre-gate, worth recording but not a new task.",
   "task_refs": []
  },
  "D6-3583-03": {
   "required_outcome": "Port the tensor-core QSA prefill kernel to MFMA.",
   "review_status": "closed-with-basis",
   "review_basis": "the repository documents no prefill kernel design to port and its speed figure is a release-card number not found in the repository; the lane already has its own matrix-core attention prefill as the comparison point Dive reason: Measured gain is small and the path changes output; high port cost (mma.m16n8k16 to MFMA 16x16x16 plus indexer weights).",
   "task_refs": []
  },
  "D6-3584-00": {
   "required_outcome": "When the lane benchmarks MI210 Qwen4 (Q38FN) serving, report the three-fixture split (conversation/structured/prose) with acceptance and draft length per fixture, as Basalt's community preset does, rather than one blended tok/s.",
   "review_status": "closed-with-basis",
   "review_basis": "None; recorded in the entry and cited when the related box runs. No execution; documentation at Stage 4 through entry dispositions only. Dive reason: Reporting convention, not a build.",
   "task_refs": []
  },
  "D6-3584-01": {
   "required_outcome": "Evaluate the hottest-first routing-profile pre-placement plus periodic swap rounds against the lane's ClassLRU/RankServe replays (offline, on retained MCT1 traces): add Basalt's decay 0.85 swap-round policy as a comparison arm.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: the next expert-cache policy replay being scheduled. Adding an arm is only useful inside a replay that is already running. Dive reason: Largely duplicates existing replay work; revisit only if the hybrid moe-cache A/B shows residency-policy sensitivity.",
   "task_refs": []
  },
  "D6-3584-02": {
   "required_outcome": "Run Basalt's row-invariance idea as a test: batch_identity-style check (each slot's tokens alone vs together, greedy) on the lane's multi-slot MI210 server with experts split CPU/GPU.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: the offline quality check passes at fewer bytes and the share receipt shows attention at or above 15% of step time at d128k, or a served context no longer fits in 64 GB; the row-invariance check is triggered by any multi-slot output mismatch report. The immediate useful step is the measurement pair in the kv packet; a port before those numbers would be built on random-data quality only. Dive reason: Needs the host and fork; lane has KVU slot-fabric tracks that may already cover it.",
   "task_refs": []
  },
  "D6-3584-03": {
   "required_outcome": "Port the engine or its NVFP4 kernels.",
   "review_status": "closed-with-basis",
   "review_basis": "the engine is built on 4-bit floating-point tensor hardware that the MI210 does not have; the ideas that do transfer (context rows, fixture split, swap policy, row invariance) are kept in their own rows Dive reason: Blackwell-only kernels; only patterns transfer.",
   "task_refs": []
  },
  "D6-3585-00": {
   "required_outcome": "Add a per-kernel-task acceptance file (pre-declared, hash-pinned before the planner runs): equivalence tier EXACT (bitwise on a named case-set hash) or NUMERIC (KLD/NMSE thresholds), permitted change (work split/traversal only vs reduction-order change), output write extents, allowed dispatched kernels/library calls, and the significance rule; the keep gate refuses if the file hash at keep differs from the hash...",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P10 review gives the gap and conditions. Dive reason: Design/gate work only, allowed under op-ak-hold (launch-only). Needs a read on the host of loop/gates.py and human_only_paths.yaml to place it.",
   "task_refs": [
    {
     "owner": "handoffs/active/autokernel-akx-program.md",
     "task_id": "AKX-TASK-ACCEPTANCE-FILE-1",
     "task_text": "- [ ] **AKX-TASK-ACCEPTANCE-FILE-1** [non-inference] Add a per-kernel-task acceptance file that is written and hash-pinned before a candidate exists and that the keep gate checks: equivalence tier (exact bytes on a named case-set hash, or numeric with stated thresholds), permitted change class, output write extents, allowed dispatched kernels and library calls, case-table digests and the significance rule; the gate refuses a keep when the file hash differs from the hash recorded at task start, and replays the candidate on a pristine anchor tree.",
     "acceptance": "acceptance files exist for the 8 ops of the canary box, a replay of the recorded MI210 champion receipt (211 cases) through the gate with those files gives zero false rejects, and seeded candidates that edit the acceptance file, edit a reference file, or change reduction order under an exact-tier file are each refused, all in a unit test."
    }
   ]
  },
  "D6-3585-01": {
   "required_outcome": "Byte-pin the timed artifact: record sha256 of the HIP code object / libggml-hip / CPU shared object in both the correctness leg and the timing leg of a keep, and refuse a keep when they differ or when the digest is missing.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P10 review gives the gap and conditions. Dive reason: Cheap, offline replay; no loop launch.",
   "task_refs": [
    {
     "owner": "handoffs/active/autokernel-akx-program.md",
     "task_id": "AKX-ARTIFACT-BYTE-PIN-1",
     "task_text": "- [ ] **AKX-ARTIFACT-BYTE-PIN-1** [non-inference] Record the sha256 of the timed artifact (HIP code object or shared library, CPU shared object) in both the correctness leg and the timing leg of a keep and refuse a keep when the digests differ or one is missing; report how many recorded keeps already satisfy this.",
     "acceptance": "a unit test refuses a keep whose two digests differ or are absent, and a replay over the 117 recorded keeps reports the count with both digests present and equal."
    }
   ]
  },
  "D6-3585-02": {
   "required_outcome": "Record the guarded-fast-path-with-fallback pattern in the planner seeds: specialize on a runtime precondition (alignment, shape class, table validity, aliasing) and jump to the incumbent path when it fails, so the incumbent stays the semantic reference.",
   "review_status": "closed-with-basis",
   "review_basis": "None; recorded in the entry and cited when the related box runs. No execution; documentation at Stage 4 through entry dispositions only. Dive reason: Pattern is already common in ggml dispatch; no new work.",
   "task_refs": []
  },
  "D6-3585-03": {
   "required_outcome": "Do not pursue Lean/Arm64 proof tooling for HIP or AVX-512; monitor for an x86 release by Tacit or a CDNA semantics in Lean.",
   "review_status": "closed-with-basis",
   "review_basis": "the Lean machine model covers Arm64 integer code only, with no x86 or CDNA semantics, and floating point, vector instructions and threads are outside what it proves; equivalence is enforced here by bit-identity and KLD gates Dive reason: No GCN/CDNA or x86 model exists in the sources; port cost is a research project.",
   "task_refs": []
  },
  "D6-3589-00": {
   "required_outcome": "Add a local per-tensor twin signal to GGUF-RECIPE-SEARCH: with a frozen reference (BF16 or Q8_0 per the REFTRACES manifest) and the candidate file, dump per-layer hidden-state or per-tensor layer-output error on the search-split tokens and rank candidates by it before full KLD.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P6 review gives the gap and conditions. Dive reason: Cheap, uses existing REFTRACES base files; falsifiable by rank correlation.",
   "task_refs": [
    {
     "owner": "handoffs/active/quantization-and-low-bit.md",
     "task_id": "GGUF-RECIPE-LAYER-PROXY-1",
     "task_text": "- [ ] **GGUF-RECIPE-LAYER-PROXY-1** [inference] Compute a per-layer output-error signal (candidate against the frozen reference on the search-split tokens) for the first 20 scored GGUF-RECIPE-SEARCH candidates and report its rank correlation with the scorer KLD, so later candidates can be pruned before full KLD.",
     "acceptance": "a JSON receipt holds per-layer output MSE and the scorer KLD for 20 candidates, the Spearman rho between summed layer error and KLD with a bootstrap interval, and a verdict: use as a pre-filter (rho >= 0.8 and the best 5 by KLD all inside the best 10 by proxy) or do not. Stop rule: model the GGUF-RECIPE-SEARCH target · build as that box · metric Spearman rho of proxy vs KLD (higher) · question: can a cheap layer-error proxy rank candidates well enough to skip full KLD · effect vs error: with n=20 a true rho of 0.8 has a 95% interval of roughly 0.55-0.92 · checkpoints: 10 candidates, then 20 · stop on answer: rho >= 0.8 with lower bound >= 0.5 adopts the pre-filter · futility: rho < 0.4 at 10 candidates stops"
    }
   ]
  },
  "D6-3589-01": {
   "required_outcome": "Record the black-box-vs-targeted-control result as knowledge: scalar-PPL-only controls forfeited most of the gain in the paper's n=4 test.",
   "review_status": "closed-with-basis",
   "review_basis": "None; recorded in the entry and cited when the related box runs. No execution; documentation at Stage 4 through entry dispositions only. Dive reason: Evidence is from LLM program search with 4 seeds, not discrete type-map search.",
   "task_refs": []
  },
  "D6-3590-00": {
   "required_outcome": "CPU prototype of a CHALICE-style Hessian-aware re-quantizer for one Q4_K tensor (then IQ4_XS): collect full H=XX^T from the reference on calibration tokens for one layer input, start from the llama.cpp imatrix-quantized Q4_K codes, run exact-verifier coordinate/scale moves on d (fp16), dmin, sc/m (0..63) and 4-bit codes, repack to legal Q4_K bytes, verify round-trip through ggml dequantize and compare F and...",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P6 review gives the gap and conditions. Dive reason: Lowest-risk quality lever that leaves file format and decode kernels unchanged; paper itself flags GGUF as the same problem.",
   "task_refs": [
    {
     "owner": "handoffs/active/quantization-and-low-bit.md",
     "task_id": "Q4K-HESSIAN-SCALE-REFIT-PROBE-1",
     "task_text": "- [ ] **Q4K-HESSIAN-SCALE-REFIT-PROBE-1** [inference] On one Q4_K tensor of a served model, compare at identical bytes the stock imatrix quantizer, an imatrix-weighted exact-error refit of the sub-block scales, mins and super-block d and dmin, and a damped block-Hessian refit, by layer-output error on a held-out calibration split and by scorer KLD with that one tensor replaced.",
     "acceptance": "a JSON receipt holds held-out layer-output error for stock Q4_K, the imatrix-weighted exact refit and the block-Hessian refit on one 4096-wide tensor, proof that each output is a legal Q4_K block stream (round trip through ggml dequantize), the single-tensor-swap KLD for each arm, and a verdict: a requantization pass after recipe search is worth building (block-Hessian arm gains >= 3% on held-out data), or the idea is closed for Q4_K. Stop rule: model one served Q4_K model (27B class) · build Super-Champion 97163a1a5 quantizer · metric held-out layer-output error reduction % and single-tensor KLD (lower) · question: does a block-Hessian refit beat imatrix Q4_K at the same bytes · effect vs error: exact error is deterministic; require >= 3% held-out reduction and KLD not worse · checkpoints: imatrix-weighted refit, then block-Hessian refit · stop on answer: block-Hessian arm >= 3% on held-out decides to scope a pass · futility: both arms < 3% or a gain that vanishes on held-out data closes the idea for Q4_K"
    }
   ]
  },
  "D6-3590-01": {
   "required_outcome": "Track SOAR/ScaleSweep/SoScale/OSFP4 (the other FP4 scale-search papers CHALICE builds on) for a Hessian-aware scale step that is simpler than CHALICE's full sweep.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: a decision to quantize Qwen4 to EXL3 in-house (quantizer port), a same-corpus BF16 reference for the SAGE packs (KLD), the one-tensor refit clearing 3% (scale-search methods), or 20 scored recipe candidates existing (proxy search). The cheap deciding steps are already boxes in the recipe packet and the fixture packet; the rest has no consumer until one of those triggers fires. The quantizer port is not blocked by upstream: it is unfunded until the lane needs its own EXL3 quant. Dive reason: Titles seen only in search results and CHALICE references.",
   "task_refs": []
  },
  "D6-3591-00": {
   "required_outcome": "Add timing with rotated input addresses and base-pointer alignments to op-level perf mode (the screen before serving A/B): allocate a pool of input copies larger than L2/L3 (MI210 L2 8 MB; Zen 5 32 MB L3 per CCD) and cycle copies per iteration; report paired median with and without rotation.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P10 review gives the gap and conditions. Dive reason: Needs a host run but is not an AK loop launch; consistent with op-ak-hold (launch-only).",
   "task_refs": [
    {
     "owner": "handoffs/active/autokernel-akx-program.md",
     "task_id": "AKX-ADDR-ROTATION-TIMING-1",
     "task_text": "- [ ] **AKX-ADDR-ROTATION-TIMING-1** [inference] Add input-address and base-alignment rotation to op-level timing (a pool of input copies larger than the cache, cycled per iteration, and base offsets of 0, 4, 16 and 64 bytes) and measure whether fixed-buffer timing flatters any of the 8 canary-box ops on MI210 and Zen 5.",
     "acceptance": "a JSON receipt holds, for each of the 8 ops on each device, the paired median of the champion timed against itself with fixed and with rotated buffers and the A/A noise, flags every op whose median moves by more than the A/A noise, and shows the canary cases pass at all four base offsets. Stop rule: model none (op-level) · build Super-Champion 97163a1a5 · metric median op time fixed vs rotated (descriptive) · question: does fixed-address timing bias the op-level screen · effect vs error: unknown; compare against the measured A/A noise of each op · checkpoints: MI210 ops, then Zen 5 ops · stop on answer: no op beyond A/A noise on a device closes that device with rotation left optional · futility: none"
    }
   ]
  },
  "D6-3591-01": {
   "required_outcome": "Banned-call and dispatch allowlist scan per kernel task: record dispatched kernel symbols (GPU: roctracer/rocprof kernel names; CPU: nm -u and call-target diff) during the correctness and timed legs and fail if a candidate adds library GEMM/attention routes (rocBLAS, hipBLASLt, AITER, MIOpen), host copies or synchronizations in the timed region, or reuses the incumbent kernel, unless the task's acceptance file...",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P10 review gives the gap and conditions. Dive reason: Design plus fixtures; no loop launch.",
   "task_refs": [
    {
     "owner": "handoffs/active/autokernel-akx-program.md",
     "task_id": "AKX-DISPATCH-ALLOWLIST-SCAN-1",
     "task_text": "- [ ] **AKX-DISPATCH-ALLOWLIST-SCAN-1** [non-inference] Record the dispatched kernel symbols and library call targets of a candidate in the correctness and timed legs and fail a keep when it adds a vendor library route, a host copy or synchronization in the timed region, or reuse of the incumbent kernel, unless the task acceptance file allows it.",
     "acceptance": "three seeded cheat fixtures (candidate calls a vendor BLAS route, candidate computes on the host with a copy back, candidate memoizes on the source pointer) are all flagged and current champions raise zero flags, in a test that runs without launching the search loop."
    }
   ]
  },
  "D6-3591-02": {
   "required_outcome": "Add hidden gate cases: a seeded shape/dtype/alignment generator whose seed and outputs are held by the evaluator (analogue of 20 public + 80 hidden), larger than the visible canary set, with a degeneracy check (distinct shapes, non-constant outputs, nonzero read set) before use; a keep needs the hidden set to pass.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P10 review gives the gap and conditions. Dive reason: Offline design, allowed under the hold.",
   "task_refs": [
    {
     "owner": "handoffs/active/autokernel-akx-program.md",
     "task_id": "AKX-HIDDEN-CASES-1",
     "task_text": "- [ ] **AKX-HIDDEN-CASES-1** [non-inference] Add hidden gate cases produced by a seeded shape, dtype and alignment generator whose seed and outputs are stored outside every path a planner can read, at four times the visible case count with the same coverage rules and a degeneracy check, and require them to pass for a keep.",
     "acceptance": "hidden sets exist for the 8 ops of the canary box, champions pass them with zero false rejects, the seeded boundary and race faults are caught on the hidden set at a rate at least equal to the visible set, the generator rejects degenerate sets (repeated shapes, constant outputs, empty read set), and a test shows the planner sandbox cannot read the seed."
    }
   ]
  },
  "D6-3591-03": {
   "required_outcome": "Scoring: keep S as is (identical to the CANN difference form; descriptive_only); add a compute term to Tsol for compute-bound MFMA/AVX-512 ops (max over bytes/BW and flops/peak, as the six-unit max in T_HW) before using S on prefill GEMMs; keep the tripwire's hold-not-reject on beyond-limit results (cap and attribution review analogue).",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: the score being used to rank prefill GEMM candidates, or autonomous search resuming. Search loops are retired, so no keep is produced that these fields could change; the hardening boxes cover what protects today's manual A/Bs. Dive reason: Loop retired for continuous search; only matters if prefill kernels are scored.",
   "task_refs": []
  },
  "D6-3591-04": {
   "required_outcome": "Content-address the task/case manifest: SHA-256 of each case table and generator revision in the acceptance file so results are comparable only within a revision.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P10 review gives the gap and conditions. Dive reason: Covered by the acceptance-file task.",
   "task_refs": [
    {
     "owner": "handoffs/active/autokernel-akx-program.md",
     "task_id": "AKX-TASK-ACCEPTANCE-FILE-1",
     "task_text": "- [ ] **AKX-TASK-ACCEPTANCE-FILE-1** [non-inference] Add a per-kernel-task acceptance file that is written and hash-pinned before a candidate exists and that the keep gate checks: equivalence tier (exact bytes on a named case-set hash, or numeric with stated thresholds), permitted change class, output write extents, allowed dispatched kernels and library calls, case-table digests and the significance rule; the gate refuses a keep when the file hash differs from the hash recorded at task start, and replays the candidate on a pristine anchor tree.",
     "acceptance": "acceptance files exist for the 8 ops of the canary box, a replay of the recorded MI210 champion receipt (211 cases) through the gate with those files gives zero false rejects, and seeded candidates that edit the acceptance file, edit a reference file, or change reduction order under an exact-tier file are each refused, all in a unit test."
    }
   ]
  },
  "D6-3592-00": {
   "required_outcome": "Host check then paired A/B of the hnorm fix on the Qwen4-35B-A3B MTP path: git merge-base --is-ancestor 0a069810 HEAD; if absent cherry-pick the 2-hunk diff onto the fork's qwen4exp.cpp (fork graph_mtp near qwen4exp.cpp:596 per speculative-decoding.md:L30) and run old vs new on MI210 (Q8_0, np=1) and Zen 5 48T (Q8_0, same as Chain #86), reporting acceptance per draft position (pos1/pos2/pos3) plus 0 token diffs...",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P9 review gives the gap and conditions. Dive reason: Cheap, bounded, backend-agnostic; fork likely lacks it; Chain #86 already has the d=2 baseline to compare against.",
   "task_refs": [
    {
     "owner": "handoffs/active/model-evaluation-queue.md",
     "task_id": "QWEN4-MTP-HNORM-AB-1",
     "task_text": "- [ ] **QWEN4-MTP-HNORM-AB-1** [inference] Check whether the fork contains upstream commit 0a069810 (MTP hidden norm over the full hc*n_embd width), record the nextn.hnorm tensor shape of every Qwen4 and Q38FN MTP GGUF in the registry, and run a paired old-versus-new acceptance A/B on Qwen4-35B-A3B (MI210 and Zen 5) and separately on Q38FN, keeping the old binary as fallback.",
     "acceptance": "a JSON receipt holds the merge-base result, the hnorm shape per registry GGUF with a one-token load on the patched binary, and for 40 frozen greedy prompts (20 code copy/edit, 20 mixed chat, >= 256 tokens each, depth 3) the accepted-token count per draft position for old and new binaries on both devices and on Q38FN, zero token differences in no-speculation output, and a per-model verdict: adopt, gate per model family, or reject. Stop rule: model Qwen4-35B-A3B Q8_0, Q38FN UD-IQ4_XS + MTP · build Super-Champion 97163a1a5 with and without the 2-hunk change · metric accepted tokens per draft position (higher) · question: does the global hidden norm raise MTP acceptance at depth >= 2 on our GGUFs · effect vs error: about 10k drafted tokens per arm gives acceptance SE near 0.5 pp; the upstream commit message claims a gain only for self-fed draft steps · checkpoints: 20 prompts, then 40 · stop on answer: code-arm position 2+3 acceptance up >= 3 pp with interval excluding 0 at 20 prompts · futility: |delta| < 1 pp with interval width < 2 pp at 40 prompts; reject on Q38FN if any position falls > 1 pp"
    }
   ]
  },
  "D6-3592-01": {
   "required_outcome": "Record nextn.hnorm shape (gguf-dump) for every Qwen4/Q38FN MTP GGUF in the registry before the cherry-pick, and keep an old-binary fallback.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P9 review gives the gap and conditions. Dive reason: Old loader accepted either rank via TENSOR_ALLOW_RESHAPE; new one does not.",
   "task_refs": [
    {
     "owner": "handoffs/active/model-evaluation-queue.md",
     "task_id": "QWEN4-MTP-HNORM-AB-1",
     "task_text": "- [ ] **QWEN4-MTP-HNORM-AB-1** [inference] Check whether the fork contains upstream commit 0a069810 (MTP hidden norm over the full hc*n_embd width), record the nextn.hnorm tensor shape of every Qwen4 and Q38FN MTP GGUF in the registry, and run a paired old-versus-new acceptance A/B on Qwen4-35B-A3B (MI210 and Zen 5) and separately on Q38FN, keeping the old binary as fallback.",
     "acceptance": "a JSON receipt holds the merge-base result, the hnorm shape per registry GGUF with a one-token load on the patched binary, and for 40 frozen greedy prompts (20 code copy/edit, 20 mixed chat, >= 256 tokens each, depth 3) the accepted-token count per draft position for old and new binaries on both devices and on Q38FN, zero token differences in no-speculation output, and a per-model verdict: adopt, gate per model family, or reject. Stop rule: model Qwen4-35B-A3B Q8_0, Q38FN UD-IQ4_XS + MTP · build Super-Champion 97163a1a5 with and without the 2-hunk change · metric accepted tokens per draft position (higher) · question: does the global hidden norm raise MTP acceptance at depth >= 2 on our GGUFs · effect vs error: about 10k drafted tokens per arm gives acceptance SE near 0.5 pp; the upstream commit message claims a gain only for self-fed draft steps · checkpoints: 20 prompts, then 40 · stop on answer: code-arm position 2+3 acceptance up >= 3 pp with interval excluding 0 at 20 prompts · futility: |delta| < 1 pp with interval width < 2 pp at 40 prompts; reject on Q38FN if any position falls > 1 pp"
    }
   ]
  },
  "D6-3592-02": {
   "required_outcome": "Separate A/B on Q38FN (Qwen3.8-Flash-Next + MTP, qwen4exp graph) because its MTP training convention is unknown here.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P9 review gives the gap and conditions. Dive reason: No source evidence for Q38FN; the fix is justified only against Qwen4 reference implementations.",
   "task_refs": [
    {
     "owner": "handoffs/active/model-evaluation-queue.md",
     "task_id": "QWEN4-MTP-HNORM-AB-1",
     "task_text": "- [ ] **QWEN4-MTP-HNORM-AB-1** [inference] Check whether the fork contains upstream commit 0a069810 (MTP hidden norm over the full hc*n_embd width), record the nextn.hnorm tensor shape of every Qwen4 and Q38FN MTP GGUF in the registry, and run a paired old-versus-new acceptance A/B on Qwen4-35B-A3B (MI210 and Zen 5) and separately on Q38FN, keeping the old binary as fallback.",
     "acceptance": "a JSON receipt holds the merge-base result, the hnorm shape per registry GGUF with a one-token load on the patched binary, and for 40 frozen greedy prompts (20 code copy/edit, 20 mixed chat, >= 256 tokens each, depth 3) the accepted-token count per draft position for old and new binaries on both devices and on Q38FN, zero token differences in no-speculation output, and a per-model verdict: adopt, gate per model family, or reject. Stop rule: model Qwen4-35B-A3B Q8_0, Q38FN UD-IQ4_XS + MTP · build Super-Champion 97163a1a5 with and without the 2-hunk change · metric accepted tokens per draft position (higher) · question: does the global hidden norm raise MTP acceptance at depth >= 2 on our GGUFs · effect vs error: about 10k drafted tokens per arm gives acceptance SE near 0.5 pp; the upstream commit message claims a gain only for self-fed draft steps · checkpoints: 20 prompts, then 40 · stop on answer: code-arm position 2+3 acceptance up >= 3 pp with interval excluding 0 at 20 prompts · futility: |delta| < 1 pp with interval width < 2 pp at 40 prompts; reject on Q38FN if any position falls > 1 pp"
    }
   ]
  },
  "D6-3593-00": {
   "required_outcome": "Measure lm_head share of one MTP draft step (rocprofv3 on MI210, perf/ggml graph timing on Zen 5) for the Qwen3.6-35B-A3B-MTP-Q8_0 and Qwen4-35B-A3B-Q8_0 draft graphs, with the fork's existing LLAMA_MTP_DRAFT_VOCAB sub-head as the stand-in for a trimmed head.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P8 review gives the gap and conditions. Dive reason: Cheap, reuses existing profile tooling and fork env var; answers the operator's per-draft-step lm_head question without needing new weights.",
   "task_refs": [
    {
     "owner": "handoffs/active/speculative-decoding.md",
     "task_id": "MTP-LMHEAD-SHARE-1",
     "task_text": "- [ ] **MTP-LMHEAD-SHARE-1** [inference] Measure the lm_head share of one MTP draft step on MI210 and on Zen 5 for Qwen3.6-35B-A3B-MTP and Qwen4-35B-A3B at draft depth 1 and 3, with the full head and with the existing 32k draft-vocabulary sub-head.",
     "acceptance": "a JSON receipt gives lm_head time and total draft-step time per device, model, depth and head (3 repeats), and the ceiling on draft-step speedup from any trimmed head, with a verdict: trimmed-head work can pay (share >= 5% on either device) or cannot. Stop rule: model Qwen3.6-35B-A3B-MTP Q8_0, Qwen4-35B-A3B Q8_0 · build Super-Champion 97163a1a5 · metric lm_head share of draft step (descriptive) · question: what is the most a trimmed draft head can save · effect vs error: Wave 31 profile has lm_head 390.7 of 6415.9 us (6.1%) per token; kernel-time spread under 2% at 3 repeats · checkpoints: MI210, then Zen 5 · stop on answer: share < 5% on both devices closes trimmed-head work · futility: none"
    }
   ]
  },
  "D6-3593-01": {
   "required_outcome": "Find or train a Qwen3.5/3.6 MTP checkpoint with a trimmed head plus a producer for the d2t GGUF; monitor upstream for a Qwen MTP converter that writes d2t.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: a paired large-n result meeting the adoption receipt (loop port); the lm_head or draft-step share receipt showing the drafter above 10% of step time (precision A/B); the context-rows A/B passing (copy-draft diagnostic); agent prompts under 2k tokens becoming a served workload (Spancast); a funded DFlash2 retrain (acceptance-aligned recipe); a Qwen MTP checkpoint with a trimmed head appearing (d2t producer). Each item's deciding measurement is already a box in another packet or depends on an external artifact; none is blocked only by upstream inaction. Dive reason: Declined P7 (L368) already judged vocab-trim low EV; fork's own sub-head result at d32k lost acceptance and speed.",
   "task_refs": []
  },
  "D6-3593-02": {
   "required_outcome": "When the fork next syncs upstream, carry 04b24aa along with any qwen35/qwen35moe MTP changes and confirm no regression for combined GGUFs (d2t absent path).",
   "review_status": "closed-with-basis",
   "review_basis": "None; recorded in the entry and cited when the related box runs. No execution; documentation at Stage 4 through entry dispositions only. Dive reason: The absent-d2t path leaves n_vocab_out == n_vocab so behaviour is unchanged.",
   "task_refs": []
  },
  "D6-3594-00": {
   "required_outcome": "Adopt the test-time-compute adoption receipt: Eval-rigor rule: any test-time-compute (loop/depth/thinking) adoption claim must carry (a) paired per-item outcomes on n>=400 items with exact McNemar p<0.05 and CI lower bound >0, (b) a same-config rerun arm or d=1/identity control reported alongside (observed stock-vs-stock spread must be smaller than the claimed gain), (c) length-truncation-stratified result...",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P11 review gives the gap and conditions. Dive reason: Existing rules (EV-10a paired delta, EV-GREEDY-NOISE-RECEIPT-1, AEI-AP-RERUN-ARM) cover paired and rerun logic but have no explicit minimum n or truncation stratification for TTC claims.",
   "task_refs": [
    {
     "owner": "handoffs/active/eval-tower-program.md",
     "task_id": "EV-TTC-ADOPTION-RECEIPT-1",
     "task_text": "- [ ] **EV-TTC-ADOPTION-RECEIPT-1** [non-inference] Add a test-time-compute adoption rule and receipt fields to the eval tower: any loop, depth or thinking-budget adoption claim needs paired per-item outcomes on at least 400 items with an exact McNemar test and interval, a same-config rerun or identity-control arm, a both-stopped (not length-truncated) subset result, and wall-clock per correct answer; ship a required-n calculator and re-score the public looped-versus-stock trace set as the worked example.",
     "acceptance": "the receipt schema and scorer reject a claim missing any of the four fields in a unit test, the calculator returns the paired n for a given discordance rate and effect, and the worked example reproduces the public rebuttal counts (368 vs 368 solved of 475, 22 gained and 22 lost) from its traces."
    }
   ]
  },
  "D6-3596-00": {
   "required_outcome": "Eval-rigor rule/receipt for test-time-compute claims: Eval-rigor rule: any test-time-compute (loop/depth/thinking) adoption claim must carry (a) paired per-item outcomes on n>=400 items with exact McNemar p<0.05 and CI lower bound >0, (b) a same-config rerun arm or d=1/identity control reported alongside (observed stock-vs-stock spread must be smaller than the claimed gain), (c) length-truncation-stratified...",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P11 review gives the gap and conditions. Dive reason: Same pattern already seen in LOOPED-FLASH-RESCORE-1 (94% of the LCB gain was truncation relief).",
   "task_refs": [
    {
     "owner": "handoffs/active/eval-tower-program.md",
     "task_id": "EV-TTC-ADOPTION-RECEIPT-1",
     "task_text": "- [ ] **EV-TTC-ADOPTION-RECEIPT-1** [non-inference] Add a test-time-compute adoption rule and receipt fields to the eval tower: any loop, depth or thinking-budget adoption claim needs paired per-item outcomes on at least 400 items with an exact McNemar test and interval, a same-config rerun or identity-control arm, a both-stopped (not length-truncated) subset result, and wall-clock per correct answer; ship a required-n calculator and re-score the public looped-versus-stock trace set as the worked example.",
     "acceptance": "the receipt schema and scorer reject a claim missing any of the four fields in a unit test, the calculator returns the paired n for a given discordance rate and effect, and the worked example reproduces the public rebuttal counts (368 vs 368 solved of 475, 22 gained and 22 lost) from its traces."
    }
   ]
  },
  "D6-3597-00": {
   "required_outcome": "Port-evidence threshold for a llama.cpp loop path on qwen4exp: fund the port (est. 3-5 eng-days per LOOPED-FLASH note: virtual layers for core L12..27 with (T-1)*12 GDN + (T-1)*4 QSA state slots, HC entry blender, 4 mixers, per-pass state in spec-decode rollback) only if a paired offline re-score of a published trace set shows n>=400, exact McNemar p<0.05, gain >=2 pp on both-stopped items, AND wall-clock per...",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: a paired large-n result meeting the adoption receipt (loop port); the lm_head or draft-step share receipt showing the drafter above 10% of step time (precision A/B); the context-rows A/B passing (copy-draft diagnostic); agent prompts under 2k tokens becoming a served workload (Spancast); a funded DFlash2 retrain (acceptance-aligned recipe); a Qwen MTP checkpoint with a trimmed head appearing (d2t producer). Each item's deciding measurement is already a box in another packet or depends on an external artifact; none is blocked only by upstream inaction. Dive reason: Evidence below the threshold; port cost bounded and known.",
   "task_refs": []
  },
  "D6-3598-00": {
   "required_outcome": "GGUF-side reversible overlay loader for the Mubit patch: at load, read the patch (6,144 global row ids + BF16 deltas), keep them in a side table keyed by global PLE row, add delta to the dequantized gathered row in F32 at lookup time (no requantization of the 20.48B-param table), and swap in dequant+delta+requant copies of the four layer 36-39 tail tensors (1.05M params each) from a kept original. Row width 128...",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P14 review gives the gap and conditions. Dive reason: Cheap CPU-only loader plus KLD/ability check on existing eval harness; recall validation is gated on the authors releasing facts. Low priority behind the Qwen4 bring-up (QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1, model-evaluation-queue.md:233).",
   "task_refs": [
    {
     "owner": "handoffs/active/memory-program.md",
     "task_id": "MEM-QWEN4-PLE-OVERLAY-PROBE-1",
     "task_text": "- [ ] **MEM-QWEN4-PLE-OVERLAY-PROBE-1** [inference] Build a reversible load-time overlay for a sparse patch of Qwen4's n-gram table on the GGUF path (delta added to the gathered row at lookup, originals kept), apply the public 512-fact patch to Qwen4-35B-A3B Q8_0, and run an independent general-ability check of patched against unpatched.",
     "acceptance": "a JSON receipt confirms the GGUF row index equals the patch's global row id on 10 probed rows, gives KLD and top-token agreement of patched vs unpatched on the 10,240-token reference run for table-only, tail-only and both arms, and paired McNemar results on the pinned 198-item suite plus an instruction-following slice (n >= 200) and a code slice (n >= 100) with the same seeds, with a verdict: overlay is safe to evaluate further, or not. Stop rule: model Qwen4-35B-A3B Q8_0 · build the bring-up build plus the overlay · metric paired accuracy difference and KLD (lower is safer) · question: does the patch leave general ability intact on our quantized model · effect vs error: n=198 paired resolves a loss of about 5 points; the card reports off-topic KL median 0.00475 · checkpoints: row-index check, KLD run, then the paired suites · stop on answer: no arm loses more than 2 points and KLD median within 10x of the card · futility: any arm losing more than 2 points on the 198-item suite stops"
    }
   ]
  },
  "D6-3598-01": {
   "required_outcome": "Ask Mubit for the 512-fact set, prompts, rephrases, baseline definition and the table-only (92%) patch; read EngramEdit (arXiv 2610.10533) as the independent method comparison.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: the authors releasing the fact set, or the overlay probe passing its ability check; the recall check must then score full answers, at least two unseen paraphrases per fact and a same-relation control set. Recall cannot be measured without the facts; the ability check is the step that can run now and is a box. Dive reason: No data available from the repo today.",
   "task_refs": []
  },
  "D6-3599-00": {
   "required_outcome": "Run our own paired harness x sampler A/B on the Qwen4 slot rather than inheriting board ranks; fold the board's 0.2-vs-1.0 hang metric (call past 600 s or 30k tokens) into the receipt.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P12 review gives the gap and conditions. Dive reason: Needs inference window; design is cheap.",
   "task_refs": [
    {
     "owner": "handoffs/active/harness-program.md",
     "task_id": "HARNESS-QWEN4-SAMPLER-AB-1",
     "task_text": "- [ ] **HARNESS-QWEN4-SAMPLER-AB-1** [inference] Run a paired sampler A/B on the Qwen4 slot through our own harness: temperature 1.0, 0.6 and 0.2 crossed with min_p 0 and 0.1 (top_p 0.95, top_k 20), on the pinned task suite with 3 seeded attempts per arm, after confirming the sampler the harness actually sends and probing a bare reasoning-off request against the chat template.",
     "acceptance": "a JSON receipt records the temperature seen in the request tap for a 10-turn session, the HTTP status and output of a bare reasoning-off request on the Qwen4 template, and per arm the resolved rate with a paired interval, the hang rate (call past 600 s or 30k tokens), mean output tokens and wall-clock on the same tasks, with a default sampler chosen or the official one kept. Stop rule: model Qwen4-35B-A3B Q8_0 · build the bring-up build · metric resolved rate (higher) and hang rate (lower) · question: which sampler should the Qwen4 slot default to · effect vs error: at 198 tasks x 3 attempts the interval is about +/- 6.7 points, so only gaps above about 9 points are resolved; the hang-rate contrast (about 33% vs 4%) is resolved by 48 long calls per arm · checkpoints: hang-rate screen on 48 long tasks for all 6 arms, then the full suite for the surviving arms · stop on answer: drop any arm with hang rate above 10% at the screen · futility: if the two min_p arms differ by < 3 points at 100 tasks keep min_p 0"
    }
   ]
  },
  "D6-3599-01": {
   "required_outcome": "Watch results/index.json releases for Qwen4 re-runs and per-harness sampler disclosures.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: a new board release with Qwen4 re-runs or per-harness sampler disclosures. Our own A/B is the immediate step; the board is context. Dive reason: Board is versioned (v0.1.16 changed Flint scores by up to 6.7 points).",
   "task_refs": []
  },
  "D6-3600-00": {
   "required_outcome": "Sampler A/B on the Qwen4 slot: 3 temperatures x 2 min_p arms on our own harness tasks.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P12 review gives the gap and conditions. Dive reason: Cheap config A/B, inference-gated; fits the inference window after Qwen4 bring-up.",
   "task_refs": [
    {
     "owner": "handoffs/active/harness-program.md",
     "task_id": "HARNESS-QWEN4-SAMPLER-AB-1",
     "task_text": "- [ ] **HARNESS-QWEN4-SAMPLER-AB-1** [inference] Run a paired sampler A/B on the Qwen4 slot through our own harness: temperature 1.0, 0.6 and 0.2 crossed with min_p 0 and 0.1 (top_p 0.95, top_k 20), on the pinned task suite with 3 seeded attempts per arm, after confirming the sampler the harness actually sends and probing a bare reasoning-off request against the chat template.",
     "acceptance": "a JSON receipt records the temperature seen in the request tap for a 10-turn session, the HTTP status and output of a bare reasoning-off request on the Qwen4 template, and per arm the resolved rate with a paired interval, the hang rate (call past 600 s or 30k tokens), mean output tokens and wall-clock on the same tasks, with a default sampler chosen or the official one kept. Stop rule: model Qwen4-35B-A3B Q8_0 · build the bring-up build · metric resolved rate (higher) and hang rate (lower) · question: which sampler should the Qwen4 slot default to · effect vs error: at 198 tasks x 3 attempts the interval is about +/- 6.7 points, so only gaps above about 9 points are resolved; the hang-rate contrast (about 33% vs 4%) is resolved by 48 long calls per arm · checkpoints: hang-rate screen on 48 long tasks for all 6 arms, then the full suite for the surviving arms · stop on answer: drop any arm with hang rate above 10% at the screen · futility: if the two min_p arms differ by < 3 points at 100 tasks keep min_p 0"
    }
   ]
  },
  "D6-3601-00": {
   "required_outcome": "Offline replay of KV2 scorer (KeyDiff proxy -> probe reconstruction -> max attention) on one long agent prefix at 2/5/10% budgets against the deployed Expected-Attention compaction, with a task-accuracy check, using the existing 60-item AM-PORT-2B-style harness.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: the scorer replay reaching within 3 items of the full cache at keep 0.8 (fused extraction, Qwen4 estimator), or a dense model entering the lineup (KV2 replay). The replay box decides whether any of this is worth doing. Dive reason: Lane has a deployed scorer (EA) with a known failure on the hybrid 27B; KV2 is the first training-free alternative with a measured 2-5% win. Gated on the EA-POOL-SCREEN result so scorer resolution and eviction mechanics are separated first.",
   "task_refs": []
  },
  "D6-3602-00": {
   "required_outcome": "Build a load-dependent speculation on/off policy table at np=1/4/8 for the Qwen4 MI210 lane and the Zen 5 lane, using existing measurements (Wave 31 non-spec step times: np=1@128k 9.23 ms ITL, np=4@32k 19.75 ms ITL, np=8@32k 29.85 ms ITL, progress/2026-12/2026-12-05-s1.md:L71-L79 @ 5d731fe; DFlash2 np=4 results SPEC-CONF-2 and SPEC-COPY-PROBE-1, speculative-decoding.md:L100-L101 and L124 @ 5d731fe) to locate B*.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P3 review gives the gap and conditions. Dive reason: Pure table from retained data plus one gap-filling run; informs controller design the lane already specified.",
   "task_refs": [
    {
     "owner": "handoffs/active/speculative-decoding.md",
     "task_id": "SPEC-NP-ONOFF-CURVE-1",
     "task_text": "- [ ] **SPEC-NP-ONOFF-CURVE-1** [inference] Measure speculation on versus off throughput on MI210 at np = 1, 2, 4, 6 and 8 for Qwen3.8-27B with the production DFlash2 drafter and for Qwen4-35B-A3B with MTP, and record the np above which speculation loses as a one-line serving rule.",
     "acceptance": "a JSON receipt holds paired ABBA spec-on and spec-off aggregate tok/s, p50 and p95 inter-token latency and acceptance at each np for both models on one frozen greedy request set, and states the crossover np per model or that speculation wins at every measured np. Stop rule: model Qwen3.8-27B Q8_0 + DFlash2, Qwen4-35B-A3B Q8_0 + MTP · build Super-Champion 97163a1a5 · metric aggregate tok/s ratio on/off (higher) · question: at which np does speculation stop paying · effect vs error: np=4 arms sit 2-3% under baseline, so require a ratio outside 1.00 +/- 2x ABBA spread · checkpoints: np 1, 4, 8 first, then 2 and 6 only if the sign changes between neighbours · stop on answer: same sign at 1, 4 and 8 closes the curve · futility: stop a model whose ratio is within spread at all three"
    }
   ]
  },
  "D6-3602-01": {
   "required_outcome": "Design (not build) a HIP graph cache keyed by (active slot count x spec mode) so a mode or slot-count flip hits a pre-captured graph instead of a rebuild.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P2 review gives the gap and conditions. Dive reason: The lane already diagnosed the break; JS2 adds only the per-mode half, so the composite key is our own design.",
   "task_refs": [
    {
     "owner": "handoffs/active/kernel-champion-and-promotion.md",
     "task_id": "HIP-GRAPH-SLOTMODE-KEY-DESIGN-1",
     "task_text": "- [ ] **HIP-GRAPH-SLOTMODE-KEY-DESIGN-1** [non-inference] Write the design for a HIP graph cache keyed by slot-count bucket and speculation mode so a slot-count or mode change hits a pre-captured graph instead of a rebuild, with the bucket list, the per-graph memory measured on MI210 and the invalidation rules.",
     "acceptance": "a design note in the handoff names the reuse predicate that fails today, the key (slot-count bucket x spec mode x verify width), at most 8 buckets x 2 modes, the measured or bounded HBM cost per captured graph, and a go or no-go line that cites the tail-probe receipt."
    }
   ]
  },
  "D6-3602-02": {
   "required_outcome": "Evaluate remaining-step-aware queue ordering for the orchestrator's multi-slot agent traffic as a monitor item.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: orchestrator traffic showing sustained queueing beyond the slot count. At np<=8 decode latency dominates; no queue exists to reorder. Dive reason: Benefit depends on high concurrency that the lane does not currently run.",
   "task_refs": []
  },
  "D6-3603-00": {
   "required_outcome": "Measure draft-KV byte share and draft-prefill/draft-step time share for Qwen3.8-27B + DFlash2 at np=4/8 x 32k/64k on MI210 (read cache sizes from llama-server load log; draft-step share from existing round trace).",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P4 review gives the gap and conditions. Dive reason: Needs a host read/run; cheap and decision-changing",
   "task_refs": [
    {
     "owner": "handoffs/active/kv-cache-program.md",
     "task_id": "KV-ATTN-SHARE-RECEIPT-1",
     "task_text": "- [ ] **KV-ATTN-SHARE-RECEIPT-1** [inference] Produce one receipt of KV bytes and attention time as a share of decode and verify on MI210 at d64k and d128k (np 1 and np 4) for Qwen3.8-27B and Qwen4-35B-A3B under the served q8_0 K and q4_0 V cache, including draft-cache bytes and draft-step share for DFlash2 at np 4 and 8.",
     "acceptance": "a JSON receipt gives, per model and depth, KV bytes per token from config arithmetic, KV bytes read per step as a share of HBM bytes read, flash-attention kernel time as a share of step time from rocprof traces, and draft-KV bytes and draft-step share from the server load log and round trace, with the upper bound on decode gain from a 2x smaller KV stated per cell. Stop rule: model Qwen3.8-27B Q8_0, Qwen4-35B-A3B Q8_0 · build Super-Champion 97163a1a5 · metric share of step time and of bytes (descriptive) · question: is KV read cost large enough that a smaller KV format changes decode speed · effect vs error: long-context-program.md records KV reads near 10% of HBM bytes on 27B; kernel-time shares are stable to about 2% across 3 reps · checkpoints: existing traces, then missing cells · stop on answer: attention share < 15% of step time at d128k on both models makes smaller KV a capacity-only question · futility: none"
    }
   ]
  },
  "D6-3603-01": {
   "required_outcome": "Adopt only the acceptance-aligned RL recipe as an optional stage for the existing dflash2_ft trainer (path-level reward over accepted prefix) if a DFlash2 retrain is ever funded",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: a paired large-n result meeting the adoption receipt (loop port); the lm_head or draft-step share receipt showing the drafter above 10% of step time (precision A/B); the context-rows A/B passing (copy-draft diagnostic); agent prompts under 2k tokens becoming a served workload (Spancast); a funded DFlash2 retrain (acceptance-aligned recipe); a Qwen MTP checkpoint with a trimmed head appearing (d2t producer). Each item's deciding measurement is already a box in another packet or depends on an external artifact; none is blocked only by upstream inaction. Dive reason: No training today; recipe is portable but unvalidated on our targets",
   "task_refs": []
  },
  "D6-3604-00": {
   "required_outcome": "Run the released Spancast weights (zero-shot) against a Qwen3.8/Qwen4 target on our own agent-code prompts truncated to <=2k tokens, comparing tau to DFlash2/MTP and to our n-gram/suffix path, on a GPU host.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: a paired large-n result meeting the adoption receipt (loop port); the lm_head or draft-step share receipt showing the drafter above 10% of step time (precision A/B); the context-rows A/B passing (copy-draft diagnostic); agent prompts under 2k tokens becoming a served workload (Spancast); a funded DFlash2 retrain (acceptance-aligned recipe); a Qwen MTP checkpoint with a trimmed head appearing (d2t producer). Each item's deciding measurement is already a box in another packet or depends on an external artifact; none is blocked only by upstream inaction. Dive reason: Window <=2k and batch-1 do not match np 4-8 x 32k-128k; the host run is gated on a vLLM-capable box",
   "task_refs": []
  },
  "D6-3604-01": {
   "required_outcome": "Do not port or fund long-context retraining (training code unreleased; 11.2 H100-GPU-h at 2k is the known cost, unknown at 32k+).",
   "review_status": "closed-with-basis",
   "review_basis": "training code is unreleased and the published drafter loses its lead beyond 2k-token contexts, while lane agent prompts run to 32k and more Dive reason: 2,048-token training window, no training code, no batching, no CPU/ROCm numbers",
   "task_refs": []
  },
  "D6-3605-00": {
   "required_outcome": "Offline CPU quality probe: run reference_quantize/reference_dequantize (torch CPU) on real Qwen3.8-27B K/V dumps (head 256, rope 64) for k3v4/k3v3/compact, compare per-layer attention-output error and attention-output KLD with q8_0 K / q4_0 V and q4_0+Hadamard",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P4 review gives the gap and conditions. Dive reason: cheap, GPU-free, reuses shipped Apache-2.0 reference",
   "task_refs": [
    {
     "owner": "handoffs/active/kv-cache-program.md",
     "task_id": "KV-OCTAVE-OFFLINE-QUALITY-1",
     "task_text": "- [ ] **KV-OCTAVE-OFFLINE-QUALITY-1** [inference] Run the Octave reference quantizer (vLLM PR 59774 at 678cc6e, CPU PyTorch) offline on real K and V dumps from Qwen3.8-27B full-attention layers and compare attention-output error and teacher-forced KLD of the 3-bit and 3/4-bit formats against the served q8_0 K and q4_0 V cache.",
     "acceptance": "a JSON receipt holds per-layer attention-output relative error and next-token KLD for octave k3v3-compact, k3v3 and k3v4 against q8_0 K with q4_0 V on K/V dumped at 32k and 64k from at least 3 held-out long documents, bytes per token per KV head for each format, and a verdict: meets the served-cache KLD at fewer bytes, or does not. Stop rule: model Qwen3.8-27B Q8_0 · build Super-Champion 97163a1a5 · metric KLD vs f16 KV (lower) at equal or fewer bytes · question: does a 3-bit rotated codebook KV meet the served cache quality on our model · effect vs error: served cache mean KLD 0.001482 at d128k; synthetic-data error is 0.19 (3-bit) vs 0.10 (4-bit), so expect 3-bit V to be the weak arm · checkpoints: one layer, then 4 layers, then KLD · stop on answer: any format at or below served KLD with fewer bytes passes · futility: stop if per-layer error of every Octave format exceeds 2x the served cache error on the first 4 layers"
    }
   ]
  },
  "D6-3605-01": {
   "required_outcome": "Measure KV byte share and attention-kernel time share of decode at d64k/d128k (np 1 and 4, decode and MTP verify) on Qwen3.8-27B under q8_0 K / q4_0 V",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P4 review gives the gap and conditions. Dive reason: gates the whole port",
   "task_refs": [
    {
     "owner": "handoffs/active/kv-cache-program.md",
     "task_id": "KV-ATTN-SHARE-RECEIPT-1",
     "task_text": "- [ ] **KV-ATTN-SHARE-RECEIPT-1** [inference] Produce one receipt of KV bytes and attention time as a share of decode and verify on MI210 at d64k and d128k (np 1 and np 4) for Qwen3.8-27B and Qwen4-35B-A3B under the served q8_0 K and q4_0 V cache, including draft-cache bytes and draft-step share for DFlash2 at np 4 and 8.",
     "acceptance": "a JSON receipt gives, per model and depth, KV bytes per token from config arithmetic, KV bytes read per step as a share of HBM bytes read, flash-attention kernel time as a share of step time from rocprof traces, and draft-KV bytes and draft-step share from the server load log and round trace, with the upper bound on decode gain from a 2x smaller KV stated per cell. Stop rule: model Qwen3.8-27B Q8_0, Qwen4-35B-A3B Q8_0 · build Super-Champion 97163a1a5 · metric share of step time and of bytes (descriptive) · question: is KV read cost large enough that a smaller KV format changes decode speed · effect vs error: long-context-program.md records KV reads near 10% of HBM bytes on 27B; kernel-time shares are stable to about 2% across 3 reps · checkpoints: existing traces, then missing cells · stop on answer: attention share < 15% of step time at d128k on both models makes smaller KV a capacity-only question · futility: none"
    }
   ]
  },
  "D6-3605-02": {
   "required_outcome": "gfx90a port of the Octave kernels (see dive port plan): arch plumbing, i8 MFMA 16x16x16 pairs, normal-range V widening, flush-aware debias, portable-decode enable for a first correctness tier",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: the offline quality check passes at fewer bytes and the share receipt shows attention at or above 15% of step time at d128k, or a served context no longer fits in 64 GB; the row-invariance check is triggered by any multi-slot output mismatch report. The immediate useful step is the measurement pair in the kv packet; a port before those numbers would be built on random-data quality only. Dive reason: trigger: probe 1 passes and probe 2 shows capacity binds; about 1 engineer-week in vLLM, 3-4 weeks into the llama.cpp fork",
   "task_refs": []
  },
  "D6-3605-03": {
   "required_outcome": "Record the CDNA2 rule: fp16 denormal V widening and sub-2^-14 P are flushed by MFMA; the debias sum must use the post-flush value",
   "review_status": "closed-with-basis",
   "review_basis": "None; recorded in the entry and cited when the related box runs. No execution; documentation at Stage 4 through entry dispositions only. Dive reason: already partly recorded under D6-OCT-04",
   "task_refs": []
  },
  "D6-3606-00": {
   "required_outcome": "Do not probe SOAR directly; use as the data-free control arm if the scale-refit probe in the SoScale entry is run (a weight-MSE refit of Q4_K d/dmin/sub-scales vs the imatrix-weighted one).",
   "review_status": "closed-with-basis",
   "review_basis": "None; recorded in the entry and cited when the related box runs. No execution; documentation at Stage 4 through entry dispositions only. Dive reason: llama.cpp quantizers already do closed-form scale/min least squares per sub-block; SOAR adds little for integer-scale GGUF",
   "task_refs": []
  },
  "D6-3607-00": {
   "required_outcome": "Scale-only, exact-error-verified re-fit of Q4_K sub-block scales (and d/dmin) on one tensor using the full Hessian block per 32-wide sub-block, codes re-rounded, versus the stock imatrix quantizer; then arm B adds GPTQ-style column compensation.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P6 review gives the gap and conditions. Dive reason: Cheap (exact layer error needs no model run), decision-changing, and format bytes are unchanged; needs a host run, not available in the container",
   "task_refs": [
    {
     "owner": "handoffs/active/quantization-and-low-bit.md",
     "task_id": "Q4K-HESSIAN-SCALE-REFIT-PROBE-1",
     "task_text": "- [ ] **Q4K-HESSIAN-SCALE-REFIT-PROBE-1** [inference] On one Q4_K tensor of a served model, compare at identical bytes the stock imatrix quantizer, an imatrix-weighted exact-error refit of the sub-block scales, mins and super-block d and dmin, and a damped block-Hessian refit, by layer-output error on a held-out calibration split and by scorer KLD with that one tensor replaced.",
     "acceptance": "a JSON receipt holds held-out layer-output error for stock Q4_K, the imatrix-weighted exact refit and the block-Hessian refit on one 4096-wide tensor, proof that each output is a legal Q4_K block stream (round trip through ggml dequantize), the single-tensor-swap KLD for each arm, and a verdict: a requantization pass after recipe search is worth building (block-Hessian arm gains >= 3% on held-out data), or the idea is closed for Q4_K. Stop rule: model one served Q4_K model (27B class) · build Super-Champion 97163a1a5 quantizer · metric held-out layer-output error reduction % and single-tensor KLD (lower) · question: does a block-Hessian refit beat imatrix Q4_K at the same bytes · effect vs error: exact error is deterministic; require >= 3% held-out reduction and KLD not worse · checkpoints: imatrix-weighted refit, then block-Hessian refit · stop on answer: block-Hessian arm >= 3% on held-out decides to scope a pass · futility: both arms < 3% or a gain that vanishes on held-out data closes the idea for Q4_K"
    }
   ]
  },
  "D6-3608-00": {
   "required_outcome": "Specify hidden gate cases as seeded generator output with the seed held by the evaluator outside the planner's reachable paths; require the same coverage spec as visible cases (>=50% non-tile-aligned, prime-biased extents, uniqueness of numel/attrs/value-range, inf/NaN/zero ranges), 4x the visible count, plus a degeneracy check.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P10 review gives the gap and conditions. Dive reason: Design/offline only; op-ak-hold is launch-only.",
   "task_refs": [
    {
     "owner": "handoffs/active/autokernel-akx-program.md",
     "task_id": "AKX-HIDDEN-CASES-1",
     "task_text": "- [ ] **AKX-HIDDEN-CASES-1** [non-inference] Add hidden gate cases produced by a seeded shape, dtype and alignment generator whose seed and outputs are stored outside every path a planner can read, at four times the visible case count with the same coverage rules and a degeneracy check, and require them to pass for a keep.",
     "acceptance": "hidden sets exist for the 8 ops of the canary box, champions pass them with zero false rejects, the seeded boundary and race faults are caught on the hidden set at a rate at least equal to the visible set, the generator rejects degenerate sets (repeated shapes, constant outputs, empty read set), and a test shows the planner sandbox cannot read the seed."
    }
   ]
  },
  "D6-3608-01": {
   "required_outcome": "Add a score-above-bound review rule already matched by BOUND-AUDIT; no new work.",
   "review_status": "closed-with-basis",
   "review_basis": "None; recorded in the entry and cited when the related box runs. No execution; documentation at Stage 4 through entry dispositions only. Dive reason: Season-1 'flag Tcand<THW for review' equals the lane's BOUND-AUDIT/SUSPECT (autokernel-akx-program.md:L31 @ 5d731fe).",
   "task_refs": []
  },
  "D6-3609-00": {
   "required_outcome": "Write the per-task acceptance file with a pre-declared 'allowed difference' (EXACT bits vs KLD/NMSE tier, write extents, permitted reduction-order change) and a fresh-copy replay: re-apply the candidate onto a pristine anchor tree with reference files byte-checked, then run the gate.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P10 review gives the gap and conditions. Dive reason: Pattern transfer only; offline gate work allowed under op-ak-hold.",
   "task_refs": [
    {
     "owner": "handoffs/active/autokernel-akx-program.md",
     "task_id": "AKX-TASK-ACCEPTANCE-FILE-1",
     "task_text": "- [ ] **AKX-TASK-ACCEPTANCE-FILE-1** [non-inference] Add a per-kernel-task acceptance file that is written and hash-pinned before a candidate exists and that the keep gate checks: equivalence tier (exact bytes on a named case-set hash, or numeric with stated thresholds), permitted change class, output write extents, allowed dispatched kernels and library calls, case-table digests and the significance rule; the gate refuses a keep when the file hash differs from the hash recorded at task start, and replays the candidate on a pristine anchor tree.",
     "acceptance": "acceptance files exist for the 8 ops of the canary box, a replay of the recorded MI210 champion receipt (211 cases) through the gate with those files gives zero false rejects, and seeded candidates that edit the acceptance file, edit a reference file, or change reduction order under an exact-tier file are each refused, all in a unit test."
    }
   ]
  },
  "D6-3609-01": {
   "required_outcome": "Do not pursue Lean/proof tooling for HIP/AVX-512 numeric kernels on the strength of this paper.",
   "review_status": "closed-with-basis",
   "review_basis": "the proved fragment excludes floating point, vector instructions, threads and input-output, which is all of a numeric GPU or CPU kernel Dive reason: Proofs cover Lean functions only; FP is an unstated relation and SIMD/threads out of scope.",
   "task_refs": []
  },
  "D6-3610-00": {
   "required_outcome": "Only as a second-stage idea: after GGUF-RECIPE-SEARCH has 20+ scored candidates, offline-test 3-5 hand-written or LLM-written per-tensor proxies (e.g. weight-norm x activation-entropy x depth decay, imatrix-weighted weight error) for Spearman >= 0.8 against the scorer KLD; discover nothing new until that baseline exists.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: a decision to quantize Qwen4 to EXL3 in-house (quantizer port), a same-corpus BF16 reference for the SAGE packs (KLD), the one-tensor refit clearing 3% (scale-search methods), or 20 scored recipe candidates existing (proxy search). The cheap deciding steps are already boxes in the recipe packet and the fixture packet; the rest has no consumer until one of those triggers fires. The quantizer port is not blocked by upstream: it is unfunded until the lane needs its own EXL3 quant. Dive reason: No LLM evidence in the paper; the lane's own oracle is cheap enough that proxy discovery is secondary; revisit once SEARCH produces data",
   "task_refs": []
  },
  "D6-3611-00": {
   "required_outcome": "Carry the post's sampler (temp 1.0, top-p 0.95, top-k 20, min-p 0.0) and the non-thinking-sampler caveat into the Qwen4 slot eval request template, and add a bare reasoning_effort:'off' probe to confirm or refute the Jinja HTTP 500 on the lane's Qwen4-35B-A3B.jinja",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P12 review gives the gap and conditions. Dive reason: cheap, post gives an exact reproducible trigger; lane has the template (queue L362) but no recorded probe of this flag",
   "task_refs": [
    {
     "owner": "handoffs/active/harness-program.md",
     "task_id": "HARNESS-QWEN4-SAMPLER-AB-1",
     "task_text": "- [ ] **HARNESS-QWEN4-SAMPLER-AB-1** [inference] Run a paired sampler A/B on the Qwen4 slot through our own harness: temperature 1.0, 0.6 and 0.2 crossed with min_p 0 and 0.1 (top_p 0.95, top_k 20), on the pinned task suite with 3 seeded attempts per arm, after confirming the sampler the harness actually sends and probing a bare reasoning-off request against the chat template.",
     "acceptance": "a JSON receipt records the temperature seen in the request tap for a 10-turn session, the HTTP status and output of a bare reasoning-off request on the Qwen4 template, and per arm the resolved rate with a paired interval, the hang rate (call past 600 s or 30k tokens), mean output tokens and wall-clock on the same tasks, with a default sampler chosen or the official one kept. Stop rule: model Qwen4-35B-A3B Q8_0 · build the bring-up build · metric resolved rate (higher) and hang rate (lower) · question: which sampler should the Qwen4 slot default to · effect vs error: at 198 tasks x 3 attempts the interval is about +/- 6.7 points, so only gaps above about 9 points are resolved; the hang-rate contrast (about 33% vs 4%) is resolved by 48 long calls per arm · checkpoints: hang-rate screen on 48 long tasks for all 6 arms, then the full suite for the surviving arms · stop on answer: drop any arm with hang rate above 10% at the screen · futility: if the two min_p arms differ by < 3 points at 100 tasks keep min_p 0"
    }
   ]
  },
  "D6-3611-01": {
   "required_outcome": "Compare lane MTP acceptance per depth (d2 71.63%, AL 2.440) to the post's 59-78.5% at n-max 2 as a plausibility cross-check only",
   "review_status": "closed-with-basis",
   "review_basis": "None; recorded in the entry and cited when the related box runs. No execution; documentation at Stage 4 through entry dispositions only. Dive reason: acceptance agrees in shape; throughput does not transfer across hardware",
   "task_refs": []
  },
  "D6-3611-02": {
   "required_outcome": "Do not adopt Strata or other custom engines on this evidence; the post shows stock llama.cpp beating Strata on prefill and cache reuse for this model",
   "review_status": "closed-with-basis",
   "review_basis": "the post measures stock llama.cpp ahead of the custom engine on prefill and cache reuse for this model, so there is no evidence to adopt another engine Dive reason: Strata is CUDA/HIP consumer-engine, no gain on our lanes shown",
   "task_refs": []
  },
  "D6-3612-00": {
   "required_outcome": "Dense-model scorer replay on MI210: run KVSquaredPress vs kvpress ExpectedAttentionPress on one saved long agent prefix on a dense Qwen3-8B (torch-ROCm HF, eager disabled) at compression_ratio 0.98/0.95/0.90 with a 20-question accuracy check.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: the scorer replay reaching within 3 items of the full cache at keep 0.8 (fused extraction, Qwen4 estimator), or a dense model entering the lineup (KV2 replay). The replay box decides whether any of this is worth doing. Dive reason: Lane's blocking model is the hybrid 27B/Qwen4 where this code does not run; GateSight is the direct candidate. Reopen if GateSight replay is negative and a dense lane model needs eviction.",
   "task_refs": []
  },
  "D6-3612-01": {
   "required_outcome": "Record the masking-only caveat on any bytes-saved arithmetic that cites KV2.",
   "review_status": "closed-with-basis",
   "review_basis": "None; recorded in the entry and cited when the related box runs. No execution; documentation at Stage 4 through entry dispositions only. Dive reason: Pure documentation.",
   "task_refs": []
  },
  "D6-3613-00": {
   "required_outcome": "Measure B* on MI210 as a curve: spec on vs spec off at np = 1, 2, 4, 6, 8 on Qwen3.8-27B with the production drafter, the same N requests per np, and report throughput ratio per np (the JS2 toggle_speed-test.sh output format: per-run avg/p50/p90/p95 JCT, throughput).",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P3 review gives the gap and conditions. Dive reason: Cheap, uses existing harness, closes the only rule JS2 contributes.",
   "task_refs": [
    {
     "owner": "handoffs/active/speculative-decoding.md",
     "task_id": "SPEC-NP-ONOFF-CURVE-1",
     "task_text": "- [ ] **SPEC-NP-ONOFF-CURVE-1** [inference] Measure speculation on versus off throughput on MI210 at np = 1, 2, 4, 6 and 8 for Qwen3.8-27B with the production DFlash2 drafter and for Qwen4-35B-A3B with MTP, and record the np above which speculation loses as a one-line serving rule.",
     "acceptance": "a JSON receipt holds paired ABBA spec-on and spec-off aggregate tok/s, p50 and p95 inter-token latency and acceptance at each np for both models on one frozen greedy request set, and states the crossover np per model or that speculation wins at every measured np. Stop rule: model Qwen3.8-27B Q8_0 + DFlash2, Qwen4-35B-A3B Q8_0 + MTP · build Super-Champion 97163a1a5 · metric aggregate tok/s ratio on/off (higher) · question: at which np does speculation stop paying · effect vs error: np=4 arms sit 2-3% under baseline, so require a ratio outside 1.00 +/- 2x ABBA spread · checkpoints: np 1, 4, 8 first, then 2 and 6 only if the sign changes between neighbours · stop on answer: same sign at 1, 4 and 8 closes the curve · futility: stop a model whose ratio is within spread at all three"
    }
   ]
  },
  "D6-3613-01": {
   "required_outcome": "Design the HIP-graph reuse key as (padded slot count bucket x spec mode x qlen), with power-of-two slot-count buckets capped (SGLang uses <=128 pow2 buckets, vLLM uses explicit capture sizes); enumerate at most ~8 buckets x 2 modes and measure per-graph memory on MI210.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P2 review gives the gap and conditions. Dive reason: The padding-to-bucket pattern is the transferable part of JS2/SGLang.",
   "task_refs": [
    {
     "owner": "handoffs/active/kernel-champion-and-promotion.md",
     "task_id": "HIP-GRAPH-SLOTMODE-KEY-DESIGN-1",
     "task_text": "- [ ] **HIP-GRAPH-SLOTMODE-KEY-DESIGN-1** [non-inference] Write the design for a HIP graph cache keyed by slot-count bucket and speculation mode so a slot-count or mode change hits a pre-captured graph instead of a rebuild, with the bucket list, the per-graph memory measured on MI210 and the invalidation rules.",
     "acceptance": "a design note in the handoff names the reuse predicate that fails today, the key (slot-count bucket x spec mode x verify width), at most 8 buckets x 2 modes, the measured or bounded HBM cost per captured graph, and a go or no-go line that cites the tail-probe receipt."
    }
   ]
  },
  "D6-3613-02": {
   "required_outcome": "Do not port the remaining-step SRTF scheduler or the 5 s metrics loop.",
   "review_status": "closed-with-basis",
   "review_basis": "the remaining-step scheduler and its metrics loop target queues of 64 or more concurrent jobs; the lane serves at most 8 slots, where the paper itself shows decode latency and not queueing dominates Dive reason: No queueing regime in the lane; estimator needs per-workflow trace tables the lane lacks.",
   "task_refs": []
  },
  "D6-3614-00": {
   "required_outcome": "GS-27B-SCORE: offline scorer replay on the hybrid 27B. Capture beta, g, //v// for the 48 GDN layers during one prefill of an AM-PORT-2B item (HF-transformers bf16 on host CPU or MI210, hooks only), apply the shipped configs/qwen38_27b/mlp_scorers_umax.npz and gate_heads.json in numpy, emit per-layer keep lists at keep 0.8/0.5/0.2, and score the 60-item AM-PORT-2B harness with the keep list injected into...",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P13 review gives the gap and conditions. Dive reason: Direct fit: shipped estimator for the lane's exact 27B, harness and selector already exist, Stage A is CPU-only and cheap.",
   "task_refs": [
    {
     "owner": "handoffs/active/long-context-program.md",
     "task_id": "KVC-GDN-SCORER-REPLAY-1",
     "task_text": "- [ ] **KVC-GDN-SCORER-REPLAY-1** [inference] Replay the released GateSight scorer for Qwen3.8-27B against the deployed Expected-Attention scores: first compare the two scorers' keep sets on saved prefixes without evicting, then inject keep lists into the compaction path on the 60-item harness with gate-based and flat per-head budgets and an Expected-Attention arm using mass-based per-head budgets, screening each keep set by teacher-forced KL against the full cache.",
     "acceptance": "a JSON receipt holds, for 3 prefixes of 8k-32k, the top-10% and top-20% overlap and Spearman of GateSight against Expected-Attention per attention layer with random and key-norm controls, the teacher-forced KL of each keep set against the full cache, and for keep 0.8 and 0.5 the 60-item score of each arm against the full cache, with a verdict per arm: within 3 items of full, or not. Stop rule: model Qwen3.8-27B Q8_0 (signals captured in BF16 first) · build Super-Champion 97163a1a5 · metric 60-item score vs full cache (higher) · question: is the compaction failure on hybrids a scorer problem · effect vs error: the existing KEEP rule is within 3 of 60 items of full · checkpoints: overlap stage on CPU, KL screen, then keep 0.8, then 0.5 · stop on answer: any arm within 3 items at keep 0.8 proceeds to 0.5 · futility: if GateSight and Expected-Attention keep sets overlap above 0.8 at the top 20% the scorer is not the difference and the eviction stage is skipped"
    }
   ]
  },
  "D6-3614-01": {
   "required_outcome": "Fused extraction cost check: measure what it takes to emit beta, g and //v// from the GGML gated-delta-net path in llama.cpp (read-only graph output vs hooks) and time the 864->64->1 MLP over 262K tokens on Zen 5 (AVX-512) and MI210.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: the scorer replay reaching within 3 items of the full cache at keep 0.8 (fused extraction, Qwen4 estimator), or a dense model entering the lineup (KV2 replay). The replay box decides whether any of this is worth doing. Dive reason: Gates any serving use; do after GS-27B-SCORE Stage A shows disagreement with EA.",
   "task_refs": []
  },
  "D6-3614-02": {
   "required_outcome": "Qwen4-35B-A3B estimator: run the paper's recipe (LOO labelling on ~2.4K 1K-token documents, 10 MLP groups) on the 35B-A3B.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: the scorer replay reaching within 3 items of the full cache at keep 0.8 (fused extraction, Qwen4 estimator), or a dense model entering the lineup (KV2 replay). The replay box decides whether any of this is worth doing. Dive reason: Cost is real and only justified after the 27B result.",
   "task_refs": []
  },
  "D6-3615-00": {
   "required_outcome": "Extend the existing seeded-fault proof of the AK canary suite into a small mutation-kill table: plant about 20 rule-style mutants (precision: drop fp32 accumulate to fp16 / remove softmax max-subtraction; boundary: delete tail guard, ceil->floor grid; sync: remove barrier / __syncthreads->__syncwarp; index: swap stride; semantic: tie-break flip) in one known-good HIP FA or SOFT_MAX kernel and one AVX-512 kernel,...",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P10 review gives the gap and conditions. Dive reason: The lane already planted boundary and race faults with 8/8 catch; the paper shows precision/sync/index are the other high-miss classes, so extending the same seeding is the minimal decision-changing probe. Note the AK search loops were retired 2026-12-03 and the gate library is retained (L156), so this guards the retained gate, not a live loop.",
   "task_refs": [
    {
     "owner": "handoffs/active/autokernel-akx-program.md",
     "task_id": "AKX-MUTATION-KILL-TABLE-1",
     "task_text": "- [ ] **AKX-MUTATION-KILL-TABLE-1** [inference] Plant about 20 rule-style mutants (precision, boundary, synchronization, index and tie-break) in one known-good HIP kernel and one AVX-512 kernel, run each through the full keep gate, give each survivor a bounded structured-value witness search (zeros, near-zero, extreme magnitude, sign patterns, sparsity, tail boundary and cancellation rows, about 100 cases) and report the kill rate per family with remaining survivors listed as unresolved, and add a vacuity check that fails any numeric-tier case an all-zeros or constant output would pass.",
     "acceptance": "a JSON receipt lists each mutant, its family and killed yes/no with the killing case on both devices, every survivor of the gate has a recorded witness-search result and is either killed by a new canary added in the same change or listed as unresolved (never as equivalent), and a test shows an all-zeros and a constant output fail the numeric-tier check on the longest-KV softmax or attention case. Stop rule: model none (op-level) · build Super-Champion 97163a1a5 · metric mutants killed / planted per family · question: which fault families can pass the keep gate today · effect vs error: deterministic · checkpoints: 10 HIP mutants, then 10 AVX-512 · stop on answer: 10 of 10 killed on a device closes that device with no new canary · futility: none"
    }
   ]
  },
  "D6-3615-01": {
   "required_outcome": "When a NUMERIC-tier check is used (NMSE, KLD<=0.003), record per-case output RMS next to atol-equivalent and fail the case as vacuous if an all-zeros or constant output would pass; use same-sign inputs when scaling magnitudes for stress.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P10 review gives the gap and conditions. Dive reason: One-line check on data the gate already records; verifies the paper's mechanism does not apply to our gate.",
   "task_refs": [
    {
     "owner": "handoffs/active/autokernel-akx-program.md",
     "task_id": "AKX-MUTATION-KILL-TABLE-1",
     "task_text": "- [ ] **AKX-MUTATION-KILL-TABLE-1** [inference] Plant about 20 rule-style mutants (precision, boundary, synchronization, index and tie-break) in one known-good HIP kernel and one AVX-512 kernel, run each through the full keep gate, give each survivor a bounded structured-value witness search (zeros, near-zero, extreme magnitude, sign patterns, sparsity, tail boundary and cancellation rows, about 100 cases) and report the kill rate per family with remaining survivors listed as unresolved, and add a vacuity check that fails any numeric-tier case an all-zeros or constant output would pass.",
     "acceptance": "a JSON receipt lists each mutant, its family and killed yes/no with the killing case on both devices, every survivor of the gate has a recorded witness-search result and is either killed by a new canary added in the same change or listed as unresolved (never as equivalent), and a test shows an all-zeros and a constant output fail the numeric-tier check on the longest-KV softmax or attention case. Stop rule: model none (op-level) · build Super-Champion 97163a1a5 · metric mutants killed / planted per family · question: which fault families can pass the keep gate today · effect vs error: deterministic · checkpoints: 10 HIP mutants, then 10 AVX-512 · stop on answer: 10 of 10 killed on a device closes that device with no new canary · futility: none"
    }
   ]
  },
  "D6-3616-00": {
   "required_outcome": "Add a mechanism-validation field to the keep receipt: for each accepted kernel, record the profiler signature the change was supposed to produce (LDS bytes, VGPR count, instruction mix from llvm-objdump on gfx90a; vector-op mix on Zen 5) and refuse a keep whose signature does not move as declared.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: the score being used to rank prefill GEMM candidates, or autonomous search resuming. Search loops are retired, so no keep is produced that these fields could change; the hardening boxes cover what protects today's manual A/Bs. Dive reason: Largely duplicated by D6-D08-02/04; AK search loops are retired, so no live consumer. Revisit if the operator reopens kernel search.",
   "task_refs": []
  },
  "D6-3617-00": {
   "required_outcome": "GS-REPLAY (single design, see gatingkv actionable): capture beta/g///v// for the 48 GDN layers on 3 saved prefixes (HF bf16 hooks, CPU or MI210), score with the shipped 27B npz via scorer_scores_serial, and compare against EA scores and controls.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P13 review gives the gap and conditions. Dive reason: Estimator for the lane's exact 27B ships, Stage A is CPU-only.",
   "task_refs": [
    {
     "owner": "handoffs/active/long-context-program.md",
     "task_id": "KVC-GDN-SCORER-REPLAY-1",
     "task_text": "- [ ] **KVC-GDN-SCORER-REPLAY-1** [inference] Replay the released GateSight scorer for Qwen3.8-27B against the deployed Expected-Attention scores: first compare the two scorers' keep sets on saved prefixes without evicting, then inject keep lists into the compaction path on the 60-item harness with gate-based and flat per-head budgets and an Expected-Attention arm using mass-based per-head budgets, screening each keep set by teacher-forced KL against the full cache.",
     "acceptance": "a JSON receipt holds, for 3 prefixes of 8k-32k, the top-10% and top-20% overlap and Spearman of GateSight against Expected-Attention per attention layer with random and key-norm controls, the teacher-forced KL of each keep set against the full cache, and for keep 0.8 and 0.5 the 60-item score of each arm against the full cache, with a verdict per arm: within 3 items of full, or not. Stop rule: model Qwen3.8-27B Q8_0 (signals captured in BF16 first) · build Super-Champion 97163a1a5 · metric 60-item score vs full cache (higher) · question: is the compaction failure on hybrids a scorer problem · effect vs error: the existing KEEP rule is within 3 of 60 items of full · checkpoints: overlap stage on CPU, KL screen, then keep 0.8, then 0.5 · stop on answer: any arm within 3 items at keep 0.8 proceeds to 0.5 · futility: if GateSight and Expected-Attention keep sets overlap above 0.8 at the top 20% the scorer is not the difference and the eviction stage is skipped"
    }
   ]
  },
  "D6-3617-01": {
   "required_outcome": "Qwen4-35B-A3B estimator training (10 of 40 layers) only after Stage B is KEEP.",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: the scorer replay reaching within 3 items of the full cache at keep 0.8 (fused extraction, Qwen4 estimator), or a dense model entering the lineup (KV2 replay). The replay box decides whether any of this is worth doing. Dive reason: Cost justified only by a positive 27B result.",
   "task_refs": []
  },
  "D6-3618-00": {
   "required_outcome": "Fold into GS-REPLAY Stage A/B: add (i) a teacher-forced KL of each keep-set against FULL on the reference answers as the cheap screening metric before any 60-item run, and (ii) an arm that gives EA scores the paper's mass-based per-head budgets instead of uniform keep.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P13 review gives the gap and conditions. Dive reason: Inference-only, merges into the single replay.",
   "task_refs": [
    {
     "owner": "handoffs/active/long-context-program.md",
     "task_id": "KVC-GDN-SCORER-REPLAY-1",
     "task_text": "- [ ] **KVC-GDN-SCORER-REPLAY-1** [inference] Replay the released GateSight scorer for Qwen3.8-27B against the deployed Expected-Attention scores: first compare the two scorers' keep sets on saved prefixes without evicting, then inject keep lists into the compaction path on the 60-item harness with gate-based and flat per-head budgets and an Expected-Attention arm using mass-based per-head budgets, screening each keep set by teacher-forced KL against the full cache.",
     "acceptance": "a JSON receipt holds, for 3 prefixes of 8k-32k, the top-10% and top-20% overlap and Spearman of GateSight against Expected-Attention per attention layer with random and key-norm controls, the teacher-forced KL of each keep set against the full cache, and for keep 0.8 and 0.5 the 60-item score of each arm against the full cache, with a verdict per arm: within 3 items of full, or not. Stop rule: model Qwen3.8-27B Q8_0 (signals captured in BF16 first) · build Super-Champion 97163a1a5 · metric 60-item score vs full cache (higher) · question: is the compaction failure on hybrids a scorer problem · effect vs error: the existing KEEP rule is within 3 of 60 items of full · checkpoints: overlap stage on CPU, KL screen, then keep 0.8, then 0.5 · stop on answer: any arm within 3 items at keep 0.8 proceeds to 0.5 · futility: if GateSight and Expected-Attention keep sets overlap above 0.8 at the top 20% the scorer is not the difference and the eviction stage is skipped"
    }
   ]
  },
  "D6-3619-00": {
   "required_outcome": "Do not build a diagonal scale-refit arm separate from stock imatrix; instead use H-Scale's Table 7 style window-recovery metric and Sec 3.4 layer-output-error ladder (max-abs, unweighted, diag-weighted, oracle) as the reporting template for the Q4_K scale-refit probe (see nvlocalhessian actionable).",
   "review_status": "closed-with-basis",
   "review_basis": "None; recorded in the entry and cited when the related box runs. No execution; documentation at Stage 4 through entry dispositions only. Dive reason: Method is already what llama.cpp imatrix does; this entry supplies the metric design, not a new arm.",
   "task_refs": []
  },
  "D6-3621-00": {
   "required_outcome": "Scale-only, exact-error Q4_K probe on ONE tensor, CPU only: take a stock-imatrix Q4_K tensor (already quantized with the usual tensor-wide imatrix), capture X (about 4096-16384 tokens) for that layer, build the 256x256 per-super-block Hessian H_b = X_b^T X_b (damped by 0.3 x mean diagonal as ModelOpt does), then re-fit only the 8 six-bit sc and 8 six-bit m values plus fp16 d and dmin per super-block (coordinate...",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P6 review gives the gap and conditions. Dive reason: Shrunk from a full probe to a one-tensor CPU layer-error test; host run needed (activation capture and the fork's quantizer for the A0 control). Lane grounding: no existing full-Hessian or exact-error requantizer item; imatrix items NARIQ-IMX-1/NARIQ-IMX-Q38FN are source comparisons only (handoffs/active/quantization-and-low-bit.md:L258-L269 @ 5d731fe); SEARCH at L297-L300.",
   "task_refs": [
    {
     "owner": "handoffs/active/quantization-and-low-bit.md",
     "task_id": "Q4K-HESSIAN-SCALE-REFIT-PROBE-1",
     "task_text": "- [ ] **Q4K-HESSIAN-SCALE-REFIT-PROBE-1** [inference] On one Q4_K tensor of a served model, compare at identical bytes the stock imatrix quantizer, an imatrix-weighted exact-error refit of the sub-block scales, mins and super-block d and dmin, and a damped block-Hessian refit, by layer-output error on a held-out calibration split and by scorer KLD with that one tensor replaced.",
     "acceptance": "a JSON receipt holds held-out layer-output error for stock Q4_K, the imatrix-weighted exact refit and the block-Hessian refit on one 4096-wide tensor, proof that each output is a legal Q4_K block stream (round trip through ggml dequantize), the single-tensor-swap KLD for each arm, and a verdict: a requantization pass after recipe search is worth building (block-Hessian arm gains >= 3% on held-out data), or the idea is closed for Q4_K. Stop rule: model one served Q4_K model (27B class) · build Super-Champion 97163a1a5 quantizer · metric held-out layer-output error reduction % and single-tensor KLD (lower) · question: does a block-Hessian refit beat imatrix Q4_K at the same bytes · effect vs error: exact error is deterministic; require >= 3% held-out reduction and KLD not worse · checkpoints: imatrix-weighted refit, then block-Hessian refit · stop on answer: block-Hessian arm >= 3% on held-out decides to scope a pass · futility: both arms < 3% or a gain that vanishes on held-out data closes the idea for Q4_K"
    }
   ]
  },
  "D6-3622-00": {
   "required_outcome": "Run the Part 2 OpenCode vs Pi readout on the Qwen4 slot with three added single-property arms: (a) reasoning_content replay on/off through our /v1; (b) OpenCode str_replace (9 fuzzy replacers) vs Pi multi-edit edits[]; (c) OpenCode with its default ~11 tools vs a 4-tool subset (read, bash, edit, write).",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P12 review gives the gap and conditions. Dive reason: Spike already scoped OpenCode vs Pi; arms are config switches. Sampler arms already filed by the d12 dive, do not duplicate.",
   "task_refs": [
    {
     "owner": "handoffs/active/harness-program.md",
     "task_id": "HARNESS-QWEN4-PROPERTY-ARMS-1",
     "task_text": "- [ ] **HARNESS-QWEN4-PROPERTY-ARMS-1** [inference] Add three single-property arms to the OpenCode-versus-Pi readout on the Qwen4 slot: reasoning-content replay on or off, single string-replace edits versus multi-edit calls, and the default tool set versus a four-tool set.",
     "acceptance": "a JSON receipt holds resolved rate and tool-call validity per arm on the frozen spike tasks with 3 seeds, paired by task, and names any property that moves the resolved rate by more than 20 points for extension to at least 30 tasks. Stop rule: model Qwen4-35B-A3B Q8_0 · build as the spike · metric resolved rate and tool-call validity (higher) · question: does any single harness property matter on Qwen4 · effect vs error: 8-10 tasks x 3 seeds only resolves gaps above about 20 points · checkpoints: after each property · stop on answer: a property under 20 points is closed · futility: none"
    }
   ]
  },
  "D6-3622-01": {
   "required_outcome": "Record Qwen4 sampler (T 1.0 top_p 0.95 top_k 20) explicitly in the OpenCode config for the slot and log harness-sent temperature per call.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P12 review gives the gap and conditions. Dive reason: Board evidence 16/48 vs 2/48 hangs; cheap check",
   "task_refs": [
    {
     "owner": "handoffs/active/harness-program.md",
     "task_id": "HARNESS-QWEN4-SAMPLER-AB-1",
     "task_text": "- [ ] **HARNESS-QWEN4-SAMPLER-AB-1** [inference] Run a paired sampler A/B on the Qwen4 slot through our own harness: temperature 1.0, 0.6 and 0.2 crossed with min_p 0 and 0.1 (top_p 0.95, top_k 20), on the pinned task suite with 3 seeded attempts per arm, after confirming the sampler the harness actually sends and probing a bare reasoning-off request against the chat template.",
     "acceptance": "a JSON receipt records the temperature seen in the request tap for a 10-turn session, the HTTP status and output of a bare reasoning-off request on the Qwen4 template, and per arm the resolved rate with a paired interval, the hang rate (call past 600 s or 30k tokens), mean output tokens and wall-clock on the same tasks, with a default sampler chosen or the official one kept. Stop rule: model Qwen4-35B-A3B Q8_0 · build the bring-up build · metric resolved rate (higher) and hang rate (lower) · question: which sampler should the Qwen4 slot default to · effect vs error: at 198 tasks x 3 attempts the interval is about +/- 6.7 points, so only gaps above about 9 points are resolved; the hang-rate contrast (about 33% vs 4%) is resolved by 48 long calls per arm · checkpoints: hang-rate screen on 48 long tasks for all 6 arms, then the full suite for the surviving arms · stop on answer: drop any arm with hang rate above 10% at the screen · futility: if the two min_p arms differ by < 3 points at 100 tasks keep min_p 0"
    }
   ]
  },
  "D6-3623-00": {
   "required_outcome": "Independent ability check for a GGUF PLE-patch overlay: patched vs unpatched Q8_0, same seeds, paired McNemar: our pinned full198 suite (n=198) plus IFEval 541 prompts or a >=200 slice and a code slice (>=100), plus KLD/top-p agreement on the 10,240-token run; add the EngramEdit-style six tasks only as a comparability row with n>=500 per task (their n=100 cannot resolve a 2-point loss).",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P14 review gives the gap and conditions. Dive reason: Gated behind QWEN4 bring-up; no new harness needed.",
   "task_refs": [
    {
     "owner": "handoffs/active/memory-program.md",
     "task_id": "MEM-QWEN4-PLE-OVERLAY-PROBE-1",
     "task_text": "- [ ] **MEM-QWEN4-PLE-OVERLAY-PROBE-1** [inference] Build a reversible load-time overlay for a sparse patch of Qwen4's n-gram table on the GGUF path (delta added to the gathered row at lookup, originals kept), apply the public 512-fact patch to Qwen4-35B-A3B Q8_0, and run an independent general-ability check of patched against unpatched.",
     "acceptance": "a JSON receipt confirms the GGUF row index equals the patch's global row id on 10 probed rows, gives KLD and top-token agreement of patched vs unpatched on the 10,240-token reference run for table-only, tail-only and both arms, and paired McNemar results on the pinned 198-item suite plus an instruction-following slice (n >= 200) and a code slice (n >= 100) with the same seeds, with a verdict: overlay is safe to evaluate further, or not. Stop rule: model Qwen4-35B-A3B Q8_0 · build the bring-up build plus the overlay · metric paired accuracy difference and KLD (lower is safer) · question: does the patch leave general ability intact on our quantized model · effect vs error: n=198 paired resolves a loss of about 5 points; the card reports off-topic KL median 0.00475 · checkpoints: row-index check, KLD run, then the paired suites · stop on answer: no arm loses more than 2 points and KLD median within 10x of the card · futility: any arm losing more than 2 points on the 198-item suite stops"
    }
   ]
  },
  "D6-3624-00": {
   "required_outcome": "Add the 'gfx90a fp16/bf16 MFMA flushes denormals; never encode data as fp16 denormals; P<2^-14 also flushes' rule to the kernel keep-gate checklist, citing the PyTorch note and the EXL3 proof.",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P10 review gives the gap and conditions. Dive reason: Rule exists for EXL3 but not as a general gate; matches dive d02 D6-OCT-04",
   "task_refs": [
    {
     "owner": "handoffs/active/autokernel-akx-program.md",
     "task_id": "AKX-FTZ-DENORMAL-RULE-1",
     "task_text": "- [ ] **AKX-FTZ-DENORMAL-RULE-1** [non-inference] Add to the keep-gate review checklist the rule that fp16 and bf16 MFMA and dot instructions on gfx90a flush denormal inputs and outputs to zero, so a kernel must never carry data as fp16 denormals (use a normal-range offset such as 1024+b), citing the PyTorch note and the EXL3 proof.",
     "acceptance": "the checklist section of the handoff carries the rule with both citations and names the Octave decode V widening as the worked example of a blocked port."
    }
   ]
  },
  "D6-3625-00": {
   "required_outcome": "Amend W3A-01 (mutation-kill table): when a mutant survives the gate, run a bounded structured-value witness search before counting it as equivalent: the 21 value-policy battery (zeros, near-zero/denormal, extreme magnitude, sign patterns, sparsity, last-element and tail boundary, cancellation rows) x 3 seeds, about 100 cases; report survivors as 'unresolved' (not 'equivalent') and keep them out of the kill-rate...",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P10 review gives the gap and conditions. Dive reason: Cheap (cases are seconds each), hardware-neutral, and it amends rather than adds a probe.",
   "task_refs": [
    {
     "owner": "handoffs/active/autokernel-akx-program.md",
     "task_id": "AKX-MUTATION-KILL-TABLE-1",
     "task_text": "- [ ] **AKX-MUTATION-KILL-TABLE-1** [inference] Plant about 20 rule-style mutants (precision, boundary, synchronization, index and tie-break) in one known-good HIP kernel and one AVX-512 kernel, run each through the full keep gate, give each survivor a bounded structured-value witness search (zeros, near-zero, extreme magnitude, sign patterns, sparsity, tail boundary and cancellation rows, about 100 cases) and report the kill rate per family with remaining survivors listed as unresolved, and add a vacuity check that fails any numeric-tier case an all-zeros or constant output would pass.",
     "acceptance": "a JSON receipt lists each mutant, its family and killed yes/no with the killing case on both devices, every survivor of the gate has a recorded witness-search result and is either killed by a new canary added in the same change or listed as unresolved (never as equivalent), and a test shows an all-zeros and a constant output fail the numeric-tier check on the longest-KV softmax or attention case. Stop rule: model none (op-level) · build Super-Champion 97163a1a5 · metric mutants killed / planted per family · question: which fault families can pass the keep gate today · effect vs error: deterministic · checkpoints: 10 HIP mutants, then 10 AVX-512 · stop on answer: 10 of 10 killed on a device closes that device with no new canary · futility: none"
    }
   ]
  },
  "D6-3626-00": {
   "required_outcome": "Amend the numeric tier from a global NMSE / policy threshold to a per-element derived bound for the semantics-preserving kernels: compute in float64 the case result v and S_i = sum/terms/ (same data with /w/,/a/), accept /o-v/ <= B_i with B_i = (K_blocks+2) u32 S_i (worst-case, no zero-mean assumption; u32=2^-24) + u_out/v_i/, where u_out is the output format's unit roundoff (half-ulp store), plus a deterministic...",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P10 review gives the gap and conditions. Dive reason: Closed-form, no new dependency, a few dozen lines on the host; replaces rather than adds a tier.",
   "task_refs": [
    {
     "owner": "handoffs/active/autokernel-akx-program.md",
     "task_id": "AKX-NUMERIC-TIER-ELEMENT-BOUND-1",
     "task_text": "- [ ] **AKX-NUMERIC-TIER-ELEMENT-BOUND-1** [inference] Add a per-element error bound to the numeric tier for semantics-preserving kernels (allowed error proportional to the sum of absolute terms and the accumulation length, computed in float64 per output element) with a headroom ratio in the receipt, and calibrate it with a short MI210 run that measures fp16-input MFMA accumulation error and bias against float64 on same-sign inputs for lengths 256 to 16384.",
     "acceptance": "the numeric-tier runner reports per case the worst element's error over its bound next to the existing global score, a planted one-column tail-mask fault that passes the global NMSE threshold fails the per-element bound in a test, champions pass with zero false rejects on the existing case set, and a calibration JSON from MI210 records accumulation error against length, whether the accumulator is biased toward zero, and the fitted bound constant. Stop rule: model none (op-level) · build Super-Champion 97163a1a5 · metric worst-element error over bound (must stay <= 1 for champions) · question: does a derived per-element bound catch faults the global score passes without rejecting champions · effect vs error: deterministic given the calibration constant · checkpoints: calibration run, champions replay, planted fault · stop on answer: zero false rejects and the planted fault caught · futility: if champions exceed the bound after calibration, record the measured constant and keep the global tier"
    }
   ]
  },
  "D6-3626-01": {
   "required_outcome": "One-minute MI210 calibration run: on gfx90a, measure the signed accumulation error of fp16-input MFMA (16x16x16 f16, and the i8 variant for exactness) against float64 on same-sign positive inputs for K=256..16384, test whether the accumulator is biased toward zero (numoracle's truncation test) and fit block period b; and test flush of fp16 subnormal inputs. Decide from it whether the truncation charge...",
   "review_status": "preserved",
   "review_basis": "The box asks for the same measurement or change as this row and its done-when names the deciding evidence; packet P10 review gives the gap and conditions. Dive reason: MI210 behaviour is NOT-FOUND-IN-SOURCE; the paper only reports sm_120 and sm_80 (b=16 and b=8).",
   "task_refs": [
    {
     "owner": "handoffs/active/autokernel-akx-program.md",
     "task_id": "AKX-NUMERIC-TIER-ELEMENT-BOUND-1",
     "task_text": "- [ ] **AKX-NUMERIC-TIER-ELEMENT-BOUND-1** [inference] Add a per-element error bound to the numeric tier for semantics-preserving kernels (allowed error proportional to the sum of absolute terms and the accumulation length, computed in float64 per output element) with a headroom ratio in the receipt, and calibrate it with a short MI210 run that measures fp16-input MFMA accumulation error and bias against float64 on same-sign inputs for lengths 256 to 16384.",
     "acceptance": "the numeric-tier runner reports per case the worst element's error over its bound next to the existing global score, a planted one-column tail-mask fault that passes the global NMSE threshold fails the per-element bound in a test, champions pass with zero false rejects on the existing case set, and a calibration JSON from MI210 records accumulation error against length, whether the accumulator is biased toward zero, and the fitted bound constant. Stop rule: model none (op-level) · build Super-Champion 97163a1a5 · metric worst-element error over bound (must stay <= 1 for champions) · question: does a derived per-element bound catch faults the global score passes without rejecting champions · effect vs error: deterministic given the calibration constant · checkpoints: calibration run, champions replay, planted fault · stop on answer: zero false rejects and the planted fault caught · futility: if champions exceed the bound after calibration, record the measured constant and keep the global tier"
    }
   ]
  },
  "D6-3627-00": {
   "required_outcome": "Amend the independent ability check of the GGUF n-gram/PLE patch overlay (d12 Probe 2 / w3d item 3) to add five measurements it does not yet name: (a) full-answer decode scoring, not first-token rank, with strict EM and boundary-aware hit reported separately; (b) at least two unseen paraphrase forms per fact, scored per arm tail-only / table-only / both; (c) a same-relation unwritten-entity control set (n>=50,...",
   "review_status": "closed-with-basis",
   "review_basis": "No task now. Trigger: the authors releasing the fact set, or the overlay probe passing its ability check; the recall check must then score full answers, at least two unseen paraphrases per fact and a same-relation control set. Recall cannot be measured without the facts; the ability check is the step that can run now and is a box. Dive reason: Amends an existing proposed probe; hardware-neutral; needs the overlay loader from d12 first.",
   "task_refs": []
  },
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
   "review_basis": "Recorded as the verified basis for the note-12 answer; the operational work is carried by P15. Knowledge-only.",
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
     "task_text": "- [ ] **QWEN4-MTP-EHPROJ-PR33702-PORT-1** [non-inference] Forward-port llama.cpp PR #33702 (merge `a105b1924`; the MTP eh_proj input becomes one 2D matmul in `src/models/qwen4exp.cpp`, model-graph code only) as one commit on a lane branch cut from `champion/llama-cpp`, entering the candidate only by a merge into `champion/llama-cpp` (which resets its gates); v11, v12-unified and the S1 hip-fuse branch all lack it (`intake-3520`).",
     "acceptance": "The commit is on the lane branch cut from `champion/llama-cpp`, test-llama-archs for qwen4exp passes on CPU and the HIP build, greedy text with MTP on is identical before and after, and pp2048 with MTP on vs off is recorded on the MI210 and CPU 24T."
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
   "review_basis": "Settled answers or no-port findings; they inform P16/P18/P19 and need no separate work. Knowledge-only.",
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
     "task_text": "- [ ] **CPU-FA-SPLITKV-NTH-INVARIANT-1** [non-inference] If the determinism probe confirms nth-dependent bytes, prototype an nth-independent CPU flash-attention split-KV on a lane branch cut from `champion/llama-cpp`, entering the candidate only by a merge into `champion/llama-cpp` (which resets its gates): a fixed chunk count (for example 192, divisible by 24/48/96) or fixed chunk length merged in chunk order, replacing `ceil(kv_active/nth)` (`ops.cpp:14105 @ 32a68f0`), gated by identical logits md5 at 24T/48T/96T and decode within -1% of the current split-KV (`intake-3517`).",
     "acceptance": "On the lane branch, logits md5 is identical at 24T/48T/96T on a d32k case and an MTP verify case, test-fa-rowexact passes, and tg is within -1% of the current split-KV per lane (ABBA n>=3), or the box closes with the probe's all-match verdict."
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
     "acceptance": "A probe JSON reports matched/total row hashes per relation and nth with INVALID witnesses counted, top1-top2 margins at mismatches, and a verdict on whether split-KV makes bytes nth-dependent at kv>=512; the Q8_0 vec_dot variant test passes or names the diverging variant. Stop rule: stop-on-answer at the first mismatch family (confirms thread-count dependence) or at all-match with kv>=512 (overturns the code reading); stop-on-futility if logits rows cannot be dumped without changing the measured path."
    }
   ]
  },
  "D5-W1C-03": {
   "required_outcome": "Do not port the A5 one-rounding-per-block Q8_0/Q4 dot to ggml-cpu: accuracy-only (author 12-20% lower mean error vs f64), no decode speed on a BW-bound path, and it changes every logit, forcing a re-baseline of all bit-exact receipts.",
   "review_status": "closed-with-basis",
   "review_basis": "Settled answers or no-port findings; they inform P16/P18/P19 and need no separate work. Knowledge-only.",
   "task_refs": []
  },
  "D5-W1C-04": {
   "required_outcome": "No port. Record that ea7512b's lever (keep K+1<=4 MTP verify on split-KV decode attention at >=512 ctx) is already covered by HIP vec FA parallel_blocks + combine on MI210 and by CPU split-KV for verify rows (GGML_CPU_FA_SPLIT_KV_MAX_N).",
   "review_status": "closed-with-basis",
   "review_basis": "Settled answers or no-port findings; they inform P16/P18/P19 and need no separate work. Knowledge-only.",
   "task_refs": []
  },
  "D5-W1C-05": {
   "required_outcome": "Watch the announced follow-up VNNI PR (author's fork claims 1.5-2.6x prompt on Zen 4/SPR) for its block-sum VNNI kernel; re-read only if it reports prompt throughput above llama.cpp on the same host.",
   "review_status": "closed-with-basis",
   "review_basis": "Each row is conditional on a measurement in P19 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today. Trigger: Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.",
   "task_refs": []
  },
  "D5-W1D-01": {
   "required_outcome": "Answer note-12: record in-house adapter build cost as ~93 B300-hours wall-GPU per adapter (200 steps x 7 min x 4 GPUs) on hardware (B300, FP8-class) not in this host, and token cost as a 0.2-1.8M/step range, not the 1.1-1.8M point estimate; recommend adopt-published-adapter + BF16 merge path over in-house training.",
   "review_status": "closed-with-basis",
   "review_basis": "Recorded as the verified basis for the note-12 answer; the operational work is carried by P15. Knowledge-only.",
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
     "acceptance": "A preflight JSON records load success on both devices, a TrainingTrace sample with token ids and logprobs, the per-token |dlogp| drift distribution (mean, p99, max) on >=20 fixed prompts with a complete denominator, and the measured seconds per adapter update for the chosen delivery path. Stop rule: stop-on-answer when the preflight JSON is complete on both devices; stop-on-futility if the model cannot load on either device or llama-server cannot return token ids with logprobs; no training step runs in this box."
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
     "acceptance": "A pilot JSON records the paired held-out pass@1 with 95% CI, tokens and tool calls per commonly solved task, the complete denominator, measured seconds per step, and the projected Qwen4 120-step wall time, with the go/no-go computed by the approved rule: go only if the point estimate is >= +10 pp and the paired-CI lower bound is >= +5 pp on the 150 held-out tasks. Stop rule: stop-on-answer at the 150-task readout; stop-on-futility if fewer than 30 training tasks survive the base pass-rate screen. Build: experimental llama.cpp CPU build with a Q8_0 GGUF of the pilot model."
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
     "acceptance": "A preflight JSON records load success on both devices, a TrainingTrace sample with token ids and logprobs, the per-token |dlogp| drift distribution (mean, p99, max) on >=20 fixed prompts with a complete denominator, and the measured seconds per adapter update for the chosen delivery path. Stop rule: stop-on-answer when the preflight JSON is complete on both devices; stop-on-futility if the model cannot load on either device or llama-server cannot return token ids with logprobs; no training step runs in this box."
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
     "acceptance": "A preflight JSON records load success on both devices, a TrainingTrace sample with token ids and logprobs, the per-token |dlogp| drift distribution (mean, p99, max) on >=20 fixed prompts with a complete denominator, and the measured seconds per adapter update for the chosen delivery path. Stop rule: stop-on-answer when the preflight JSON is complete on both devices; stop-on-futility if the model cannot load on either device or llama-server cannot return token ids with logprobs; no training step runs in this box."
    }
   ]
  },
  "D5-W1E-05": {
   "required_outcome": "Do not pursue bitwise rollout/trainer matching for the pilot; log the drift distribution (mean/max /dlogp/ per turn) as a measured number instead and revisit only if drift exceeds the 0.2-nat replay rule on >50% of turns.",
   "review_status": "closed-with-basis",
   "review_basis": "Recorded as the verified basis for the note-12 answer; the operational work is carried by P15. Knowledge-only.",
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
     "acceptance": "A pilot JSON records the paired held-out pass@1 with 95% CI, tokens and tool calls per commonly solved task, the complete denominator, measured seconds per step, and the projected Qwen4 120-step wall time, with the go/no-go computed by the approved rule: go only if the point estimate is >= +10 pp and the paired-CI lower bound is >= +5 pp on the 150 held-out tasks. Stop rule: stop-on-answer at the 150-task readout; stop-on-futility if fewer than 30 training tasks survive the base pass-rate screen. Build: experimental llama.cpp CPU build with a Q8_0 GGUF of the pilot model."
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
     "acceptance": "A timing JSON reports sampler us and logits D2H us per verify step as a percentage of step time for both configurations with n stated, and closes as knowledge-only if the total is below 1% of the step. Stop rule: stop-on-answer when both configurations have a timing with n stated; stop-on-futility is the under-1% close."
    }
   ]
  },
  "D5-W2A-03": {
   "required_outcome": "Conditional on D5-W2A-02 >= 3% of step: port the hierarchical-maxima exact top-k/top-p (levels max-16/max-256, 512-bin histogram tier pick, 64-bit (ordered logit, index) keys, top-p mass from FP32 block sums + FP64 merge) as a ggml HIP backend sampler that emits compact (id, logit) lists for verify rows, and lift the server-context.cpp:2876 'multiple samples per batch' TODO. Launch plainly, one WG per CU (104 on MI210), never cooperatively. Gate: bit-exact kept sets vs CPU sampler on captured verify rows, PIT/KS gate (SPEC-PIT.1), then step-ms A/B.",
   "review_status": "closed-with-basis",
   "review_basis": "Each row is conditional on a measurement in P19 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today. Trigger: Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.",
   "task_refs": []
  },
  "D5-W2A-04": {
   "required_outcome": "Record the answer to 'what replaces PDL on gfx90a': (a) fusion / persistent kernel with in-kernel prefetch before a barrier - the D5-W1A-04 route is the only one. (b) a HIP launch attribute: none documented; hipExtAnyOrderLaunch only drops ordering, has no wait/signal, and is noted unsupported on GFX9xx. (c) nothing: no. Keep ggml's PDL wrappers CUDA-only (common.cuh:119-134 @ 32a68f07a) and do not budget any launch-flag experiment.",
   "review_status": "closed-with-basis",
   "review_basis": "Settled answers or no-port findings; they inform P16/P18/P19 and need no separate work. Knowledge-only.",
   "task_refs": []
  },
  "D5-W2A-05": {
   "required_outcome": "Record a persistent-kernel launch rule: vLLM measured that on ROCm a cooperative launch goes to a separate device queue and slowed every kernel of the following HIP-graph replays (+15.6% ITL at c1, ~20 us per call, MI355X), so it launches grid-barrier kernels plainly with one program per CU. Apply to any gfx90a persistent/grid-barrier kernel (Wave 14B-Fix style) and to the dormant cooperative backend-sampling softmax (softmax.cu:637-651 -> hipLaunchCooperativeKernel @ 32a68f07a). Before any use of hipLaunchCooperativeKernel on MI210, run a 2-arm microbenchmark (cooperative vs plain launch of the same kernel inside a replayed HIP graph, n>=20 replays) to see whether gfx90a shows the same queue penalty.",
   "review_status": "closed-with-basis",
   "review_basis": "Each row is conditional on a measurement in P19 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today. Trigger: Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.",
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
     "acceptance": "A probe JSON reports matched/total row hashes per relation and nth with INVALID witnesses counted, top1-top2 margins at mismatches, and a verdict on whether split-KV makes bytes nth-dependent at kv>=512; the Q8_0 vec_dot variant test passes or names the diverging variant. Stop rule: stop-on-answer at the first mismatch family (confirms thread-count dependence) or at all-match with kv>=512 (overturns the code reading); stop-on-futility if logits rows cannot be dumped without changing the measured path."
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
   "review_basis": "Each row is conditional on a measurement in P19 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today. Trigger: Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.",
   "task_refs": []
  },
  "D5-W2C-01": {
   "required_outcome": "Record the pilot-trainer decision: AsyncGRPOTrainer is vLLM-contract-bound; for 1-GPU MI210 + CPU llama.cpp rollouts use a minimal synchronous GRPO loop with trainer-side rescoring (intake-3525 design) rather than adopting AsyncGRPO; keep AsyncGRPO as the reference for staleness/importance-ratio semantics.",
   "review_status": "closed-with-basis",
   "review_basis": "Recorded as the verified basis for the note-12 answer; the operational work is carried by P15. Knowledge-only.",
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
     "acceptance": "A pilot JSON records the paired held-out pass@1 with 95% CI, tokens and tool calls per commonly solved task, the complete denominator, measured seconds per step, and the projected Qwen4 120-step wall time, with the go/no-go computed by the approved rule: go only if the point estimate is >= +10 pp and the paired-CI lower bound is >= +5 pp on the 150 held-out tasks. Stop rule: stop-on-answer at the 150-task readout; stop-on-futility if fewer than 30 training tasks survive the base pass-rate screen. Build: experimental llama.cpp CPU build with a Q8_0 GGUF of the pilot model."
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
   "review_basis": "Settled answers or no-port findings; they inform P16/P18/P19 and need no separate work. Knowledge-only.",
   "task_refs": []
  },
  "D5-W3A-02": {
   "required_outcome": "Re-check trigger: when the MI210 stack moves off ROCm 6.2, grep the installed hip_runtime_api.h for hipLaunchKernelEx, hipLaunchAttributeProgrammatic*, and a declared hipTriggerProgrammaticLaunchCompletion. Only if all three exist: a 30-minute probe on gfx90a of a two-kernel chain (producer trigger early, consumer prologue = weight load) in a captured graph, n>=20 replays, metric = consumer start minus producer end from rocprof timestamps (lower is better), stop on first replay showing no overlap.",
   "review_status": "closed-with-basis",
   "review_basis": "Each row is conditional on a measurement in P19 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today. Trigger: Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.",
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
   "review_basis": "Each row is conditional on a measurement in P19 or an external release; ROCm 6.2 headers expose no programmatic launch attribute today. Trigger: Reopen per row: the CPU verify-sampler timing is >=3% of step; a persistent kernel is proposed (microbench cooperative launch first); the MI210 stack leaves ROCm 6.2 (grep the header for a programmatic launch attribute and trigger); an AMDGCN bitwise or symbolic checker releases code; the llm.asm VNNI PR reports a prefill gain.",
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
     "acceptance": "A probe JSON reports matched/total row hashes per relation and nth with INVALID witnesses counted, top1-top2 margins at mismatches, and a verdict on whether split-KV makes bytes nth-dependent at kv>=512; the Q8_0 vec_dot variant test passes or names the diverging variant. Stop rule: stop-on-answer at the first mismatch family (confirms thread-count dependence) or at all-match with kv>=512 (overturns the code reading); stop-on-futility if logits rows cannot be dumped without changing the measured path."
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
     "acceptance": "A probe JSON reports matched/total row hashes per relation and nth with INVALID witnesses counted, top1-top2 margins at mismatches, and a verdict on whether split-KV makes bytes nth-dependent at kv>=512; the Q8_0 vec_dot variant test passes or names the diverging variant. Stop rule: stop-on-answer at the first mismatch family (confirms thread-count dependence) or at all-match with kv>=512 (overturns the code reading); stop-on-futility if logits rows cannot be dumped without changing the measured path."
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
     "acceptance": "A pilot JSON records the paired held-out pass@1 with 95% CI, tokens and tool calls per commonly solved task, the complete denominator, measured seconds per step, and the projected Qwen4 120-step wall time, with the go/no-go computed by the approved rule: go only if the point estimate is >= +10 pp and the paired-CI lower bound is >= +5 pp on the 150 held-out tasks. Stop rule: stop-on-answer at the 150-task readout; stop-on-futility if fewer than 30 training tasks survive the base pass-rate screen. Build: experimental llama.cpp CPU build with a Q8_0 GGUF of the pilot model."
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
     "acceptance": "A preflight JSON records load success on both devices, a TrainingTrace sample with token ids and logprobs, the per-token |dlogp| drift distribution (mean, p99, max) on >=20 fixed prompts with a complete denominator, and the measured seconds per adapter update for the chosen delivery path. Stop rule: stop-on-answer when the preflight JSON is complete on both devices; stop-on-futility if the model cannot load on either device or llama-server cannot return token ids with logprobs; no training step runs in this box."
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
     "acceptance": "A preflight JSON records load success on both devices, a TrainingTrace sample with token ids and logprobs, the per-token |dlogp| drift distribution (mean, p99, max) on >=20 fixed prompts with a complete denominator, and the measured seconds per adapter update for the chosen delivery path. Stop rule: stop-on-answer when the preflight JSON is complete on both devices; stop-on-futility if the model cannot load on either device or llama-server cannot return token ids with logprobs; no training step runs in this box."
    }
   ]
  },
  "D5-W4A-03": {
   "required_outcome": "Adopt the metrics-driven bottleneck diagnostic (rollout_wait_s, backpressure_s, queue occupancy) in any sync pilot loop",
   "review_status": "closed-with-basis",
   "review_basis": "Recorded as the verified basis for the note-12 answer; the operational work is carried by P15. Knowledge-only.",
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
     "acceptance": "A probe JSON reports the gate-1 per-row dropped fraction distribution and either a futility stop (median fraction < 1e-6) or the gate-2 signed relative error of |O| for PREC=0 vs PREC=1 vs CPU, with the gate-3 KLD only if gate 2 exceeds the A/A floor. Recorded logits come from the served Qwen3.8-27B Q8_0 verify path."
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
     "acceptance": "A receipt records the per-instruction pass/fail of the CDNA2 equivalence test on the MI210 with trial counts and the added FTZ-boundary vectors, and states whether MMA-Sim is adopted as the keep-gate oracle. Stop rule: stop-on-answer at the first completed pass or fail per instruction; stop-on-futility if no ROCm PyTorch wheel can drive the MI210 under the installed ROCm 6.2 driver. Scope: instruction-level numerics that the fp16 kernels of Qwen3.8-27B and Qwen4-35B-A3B depend on; no LLM is loaded."
    }
   ]
  },
  "D5-W4B-05": {
   "required_outcome": "Knowledge only: record in the EXL3/FTZ evidence that the vendor confirms MI200 MFMA_F16/BF16/BF16_1K FTZ, and that the MIOpen alt-impl flags are convolution-only and inapplicable to ggml HIP. Fix-lever preference on gfx90a: input scaling or the f32 MFMA route ahead of an fp16 to bf16 cast.",
   "review_status": "closed-with-basis",
   "review_basis": "Settled answers or no-port findings; they inform P16/P18/P19 and need no separate work. Knowledge-only.",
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
     "acceptance": "A receipt records the per-instruction pass/fail of the CDNA2 equivalence test on the MI210 with trial counts and the added FTZ-boundary vectors, and states whether MMA-Sim is adopted as the keep-gate oracle. Stop rule: stop-on-answer at the first completed pass or fail per instruction; stop-on-futility if no ROCm PyTorch wheel can drive the MI210 under the installed ROCm 6.2 driver. Scope: instruction-level numerics that the fp16 kernels of Qwen3.8-27B and Qwen4-35B-A3B depend on; no LLM is loaded."
    }
   ]
  },
  "D5-W5A-03": {
   "required_outcome": "Keep i8 MFMA (MMQ) legs on INT-EXACT enumeration; MMA-Sim has no i8 model.",
   "review_status": "closed-with-basis",
   "review_basis": "Settled answers or no-port findings; they inform P16/P18/P19 and need no separate work. Knowledge-only.",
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
  },
  "D5-OP-D4": {
   "required_outcome": "File an exploratory box that scopes an own-harness Qwen4-35B-A3B RL adapter run (QLoRA, PLE on host, the pilot's synchronous loop) and projects its 120-step wall time from the pilot's measured seconds-per-step, gated on the local pilot.",
   "review_status": "preserved",
   "review_basis": "Operator decision D4 is binding; the box carries the scope, the gate on the pilot and a recorded projection as its done-when.",
   "task_refs": [
    {
     "owner": "handoffs/active/harness-program.md",
     "task_id": "HARNESS-ADAPTER-QWEN4-OWN-RL-EXPLORE-1",
     "task_text": "- [ ] **HARNESS-ADAPTER-QWEN4-OWN-RL-EXPLORE-1** [inference] Scope an own-harness Qwen4-35B-A3B RL adapter run (QLoRA, PLE on host, the pilot's synchronous loop) and project its 120-step wall time from the pilot's measured seconds-per-step.",
     "acceptance": "A feasibility note with the measured per-step time and the projected 120-step wall time is recorded in the handoff. Stop rule: stop-on-answer when the projection is recorded; stop-on-futility if the projected 120-step wall time exceeds two weeks, in which case no run is scoped. Build: the Qwen4-35B-A3B Q8_0 serving build timed in SPEC-NP-ONOFF-CURVE-1."
    }
   ]
  }
 },
 "proposed_tasks": [
  {
   "owner": "handoffs/active/kernel-champion-and-promotion.md",
   "task_text": "- [ ] **HIP-MMVQ-MMQ-GFX90A-CROSSOVER-1** [inference] Measure the per-type MMVQ-versus-MMQ crossover on MI210 gfx90a for Q8_0, IQ4_XS and Q4_K at verify widths ne11 = 2..8 with a temporary forced-route switch on the Super-Champion branch (97163a1a5) and on a clean upstream build at or after fda623ac, then confirm end to end at T=4 verify with np=4 and np=8 and re-run the KLD gate on any flipped route."
  },
  {
   "owner": "handoffs/active/kernel-champion-and-promotion.md",
   "task_text": "- [ ] **HIP-GRAPH-REUSE-TAIL-PROBE-1** [inference] Count HIP graph reuse and rebuilds per decode step in MI210 np=4 and np=8 bursts as the active slot count falls, report the share of wall time spent in steps after the first slot-count change and in steps with exactly one active slot, and test promoting the last active slot to the already-captured np=1 graph."
  },
  {
   "owner": "handoffs/active/kernel-champion-and-promotion.md",
   "task_text": "- [ ] **HIP-GRAPH-SLOTMODE-KEY-DESIGN-1** [non-inference] Write the design for a HIP graph cache keyed by slot-count bucket and speculation mode so a slot-count or mode change hits a pre-captured graph instead of a rebuild, with the bucket list, the per-graph memory measured on MI210 and the invalidation rules."
  },
  {
   "owner": "handoffs/active/speculative-decoding.md",
   "task_text": "- [ ] **SPEC-NP-ONOFF-CURVE-1** [inference] Measure speculation on versus off throughput on MI210 at np = 1, 2, 4, 6 and 8 for Qwen3.8-27B with the production DFlash2 drafter and for Qwen4-35B-A3B with MTP, and record the np above which speculation loses as a one-line serving rule."
  },
  {
   "owner": "handoffs/active/kv-cache-program.md",
   "task_text": "- [ ] **KV-ATTN-SHARE-RECEIPT-1** [inference] Produce one receipt of KV bytes and attention time as a share of decode and verify on MI210 at d64k and d128k (np 1 and np 4) for Qwen3.8-27B and Qwen4-35B-A3B under the served q8_0 K and q4_0 V cache, including draft-cache bytes and draft-step share for DFlash2 at np 4 and 8."
  },
  {
   "owner": "handoffs/active/kv-cache-program.md",
   "task_text": "- [ ] **KV-OCTAVE-OFFLINE-QUALITY-1** [inference] Run the Octave reference quantizer (vLLM PR 59774 at 678cc6e, CPU PyTorch) offline on real K and V dumps from Qwen3.8-27B full-attention layers and compare attention-output error and teacher-forced KLD of the 3-bit and 3/4-bit formats against the served q8_0 K and q4_0 V cache."
  },
  {
   "owner": "handoffs/active/quantization-and-low-bit.md",
   "task_text": "- [ ] **EXL3-SAGE-KHIST-FIXTURE-1** [non-inference] Read the safetensors headers of the two public SAGE-EXL3 Qwen4-35B-A3B packs (4.65 and 3.27 bpw), record the per-tensor K and codebook by tensor family, and keep the result as a mixed-K fixture for the EXL3 dispatch metadata and as a prior for a GGUF per-tensor type map."
  },
  {
   "owner": "handoffs/active/quantization-and-low-bit.md",
   "task_text": "- [ ] **GGUF-RECIPE-LAYER-PROXY-1** [inference] Compute a per-layer output-error signal (candidate against the frozen reference on the search-split tokens) for the first 20 scored GGUF-RECIPE-SEARCH candidates and report its rank correlation with the scorer KLD, so later candidates can be pruned before full KLD."
  },
  {
   "owner": "handoffs/active/quantization-and-low-bit.md",
   "task_text": "- [ ] **Q4K-HESSIAN-SCALE-REFIT-PROBE-1** [inference] On one Q4_K tensor of a served model, compare at identical bytes the stock imatrix quantizer, an imatrix-weighted exact-error refit of the sub-block scales, mins and super-block d and dmin, and a damped block-Hessian refit, by layer-output error on a held-out calibration split and by scorer KLD with that one tensor replaced."
  },
  {
   "owner": "handoffs/active/cpu-decode-roofline-program.md",
   "task_text": "- [ ] **CPU-Q8-BATCH-THREAD-BYTE-EXACT-1** [non-inference] Add a test that byte-compares the fork's Q8_0 mul_mat output per row and token across batch widths ne11 in {1,2,5,8,16,31,32,64} and thread counts {1,24,48,96} on the Zen 5 host, with the AVX-512 path on and off, against a scalar fixed-order reference."
  },
  {
   "owner": "handoffs/active/speculative-decoding.md",
   "task_text": "- [ ] **MTP-LMHEAD-SHARE-1** [inference] Measure the lm_head share of one MTP draft step on MI210 and on Zen 5 for Qwen3.6-35B-A3B-MTP and Qwen4-35B-A3B at draft depth 1 and 3, with the full head and with the existing 32k draft-vocabulary sub-head."
  },
  {
   "owner": "handoffs/active/speculative-decoding.md",
   "task_text": "- [ ] **MTP-DRAFTVOCAB-CTXROWS-AB-1** [inference] Add the prompt's most recent tokens and the anchor token to the rows scored by the 32k draft-vocabulary sub-head and re-run the d1k and d32k ABBA against the exact head and the plain sub-head."
  },
  {
   "owner": "handoffs/active/model-evaluation-queue.md",
   "task_text": "- [ ] **QWEN4-MTP-HNORM-AB-1** [inference] Check whether the fork contains upstream commit 0a069810 (MTP hidden norm over the full hc*n_embd width), record the nextn.hnorm tensor shape of every Qwen4 and Q38FN MTP GGUF in the registry, and run a paired old-versus-new acceptance A/B on Qwen4-35B-A3B (MI210 and Zen 5) and separately on Q38FN, keeping the old binary as fallback."
  },
  {
   "owner": "handoffs/active/autokernel-akx-program.md",
   "task_text": "- [ ] **AKX-TASK-ACCEPTANCE-FILE-1** [non-inference] Add a per-kernel-task acceptance file that is written and hash-pinned before a candidate exists and that the keep gate checks: equivalence tier (exact bytes on a named case-set hash, or numeric with stated thresholds), permitted change class, output write extents, allowed dispatched kernels and library calls, case-table digests and the significance rule; the gate refuses a keep when the file hash differs from the hash recorded at task start, and replays the candidate on a pristine anchor tree."
  },
  {
   "owner": "handoffs/active/autokernel-akx-program.md",
   "task_text": "- [ ] **AKX-ARTIFACT-BYTE-PIN-1** [non-inference] Record the sha256 of the timed artifact (HIP code object or shared library, CPU shared object) in both the correctness leg and the timing leg of a keep and refuse a keep when the digests differ or one is missing; report how many recorded keeps already satisfy this."
  },
  {
   "owner": "handoffs/active/autokernel-akx-program.md",
   "task_text": "- [ ] **AKX-DISPATCH-ALLOWLIST-SCAN-1** [non-inference] Record the dispatched kernel symbols and library call targets of a candidate in the correctness and timed legs and fail a keep when it adds a vendor library route, a host copy or synchronization in the timed region, or reuse of the incumbent kernel, unless the task acceptance file allows it."
  },
  {
   "owner": "handoffs/active/autokernel-akx-program.md",
   "task_text": "- [ ] **AKX-HIDDEN-CASES-1** [non-inference] Add hidden gate cases produced by a seeded shape, dtype and alignment generator whose seed and outputs are stored outside every path a planner can read, at four times the visible case count with the same coverage rules and a degeneracy check, and require them to pass for a keep."
  },
  {
   "owner": "handoffs/active/autokernel-akx-program.md",
   "task_text": "- [ ] **AKX-ADDR-ROTATION-TIMING-1** [inference] Add input-address and base-alignment rotation to op-level timing (a pool of input copies larger than the cache, cycled per iteration, and base offsets of 0, 4, 16 and 64 bytes) and measure whether fixed-buffer timing flatters any of the 8 canary-box ops on MI210 and Zen 5."
  },
  {
   "owner": "handoffs/active/autokernel-akx-program.md",
   "task_text": "- [ ] **AKX-MUTATION-KILL-TABLE-1** [inference] Plant about 20 rule-style mutants (precision, boundary, synchronization, index and tie-break) in one known-good HIP kernel and one AVX-512 kernel, run each through the full keep gate, give each survivor a bounded structured-value witness search (zeros, near-zero, extreme magnitude, sign patterns, sparsity, tail boundary and cancellation rows, about 100 cases) and report the kill rate per family with remaining survivors listed as unresolved, and add a vacuity check that fails any numeric-tier case an all-zeros or constant output would pass."
  },
  {
   "owner": "handoffs/active/autokernel-akx-program.md",
   "task_text": "- [ ] **AKX-FTZ-DENORMAL-RULE-1** [non-inference] Add to the keep-gate review checklist the rule that fp16 and bf16 MFMA and dot instructions on gfx90a flush denormal inputs and outputs to zero, so a kernel must never carry data as fp16 denormals (use a normal-range offset such as 1024+b), citing the PyTorch note and the EXL3 proof."
  },
  {
   "owner": "handoffs/active/eval-tower-program.md",
   "task_text": "- [ ] **EV-TTC-ADOPTION-RECEIPT-1** [non-inference] Add a test-time-compute adoption rule and receipt fields to the eval tower: any loop, depth or thinking-budget adoption claim needs paired per-item outcomes on at least 400 items with an exact McNemar test and interval, a same-config rerun or identity-control arm, a both-stopped (not length-truncated) subset result, and wall-clock per correct answer; ship a required-n calculator and re-score the public looped-versus-stock trace set as the worked example."
  },
  {
   "owner": "handoffs/active/harness-program.md",
   "task_text": "- [ ] **HARNESS-QWEN4-SAMPLER-AB-1** [inference] Run a paired sampler A/B on the Qwen4 slot through our own harness: temperature 1.0, 0.6 and 0.2 crossed with min_p 0 and 0.1 (top_p 0.95, top_k 20), on the pinned task suite with 3 seeded attempts per arm, after confirming the sampler the harness actually sends and probing a bare reasoning-off request against the chat template."
  },
  {
   "owner": "handoffs/active/harness-program.md",
   "task_text": "- [ ] **HARNESS-QWEN4-PROPERTY-ARMS-1** [inference] Add three single-property arms to the OpenCode-versus-Pi readout on the Qwen4 slot: reasoning-content replay on or off, single string-replace edits versus multi-edit calls, and the default tool set versus a four-tool set."
  },
  {
   "owner": "handoffs/active/long-context-program.md",
   "task_text": "- [ ] **KVC-GDN-SCORER-REPLAY-1** [inference] Replay the released GateSight scorer for Qwen3.8-27B against the deployed Expected-Attention scores: first compare the two scorers' keep sets on saved prefixes without evicting, then inject keep lists into the compaction path on the 60-item harness with gate-based and flat per-head budgets and an Expected-Attention arm using mass-based per-head budgets, screening each keep set by teacher-forced KL against the full cache."
  },
  {
   "owner": "handoffs/active/memory-program.md",
   "task_text": "- [ ] **MEM-QWEN4-PLE-OVERLAY-PROBE-1** [inference] Build a reversible load-time overlay for a sparse patch of Qwen4's n-gram table on the GGUF path (delta added to the gathered row at lookup, originals kept), apply the public 512-fact patch to Qwen4-35B-A3B Q8_0, and run an independent general-ability check of patched against unpatched."
  },
  {
   "owner": "handoffs/active/autokernel-akx-program.md",
   "task_text": "- [ ] **AKX-NUMERIC-TIER-ELEMENT-BOUND-1** [inference] Add a per-element error bound to the numeric tier for semantics-preserving kernels (allowed error proportional to the sum of absolute terms and the accumulation length, computed in float64 per output element) with a headroom ratio in the receipt, and calibrate it with a short MI210 run that measures fp16-input MFMA accumulation error and bias against float64 on same-sign inputs for lengths 256 to 16384."
  },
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
   "owner": "handoffs/active/harness-program.md",
   "task_text": "- [ ] **HARNESS-ADAPTER-QWEN4-OWN-RL-EXPLORE-1** [inference] Scope an own-harness Qwen4-35B-A3B RL adapter run (QLoRA, PLE on host, the pilot's synchronous loop) and project its 120-step wall time from the pilot's measured seconds-per-step."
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
   "task_text": "- [ ] **CPU-FA-SPLITKV-NTH-INVARIANT-1** [non-inference] If the determinism probe confirms nth-dependent bytes, prototype an nth-independent CPU flash-attention split-KV on a lane branch cut from `champion/llama-cpp`, entering the candidate only by a merge into `champion/llama-cpp` (which resets its gates): a fixed chunk count (for example 192, divisible by 24/48/96) or fixed chunk length merged in chunk order, replacing `ceil(kv_active/nth)` (`ops.cpp:14105 @ 32a68f0`), gated by identical logits md5 at 24T/48T/96T and decode within -1% of the current split-KV (`intake-3517`)."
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
   "owner": "handoffs/active/kernel-champion-and-promotion.md",
   "task_text": "- [ ] **QWEN4-HC-CHAIN-FUSION-SIZING-1** [non-inference] Size the gfx90a substitute for PDL on the Qwen4 hyper-connection chain (combine+norm, down+SiLU, up+gate mix, router GEMM): microbenchmark a two-kernel dependent chain vs the fused kernel under HIP-graph replay to get the per-boundary cost in us, and in the fused or persistent kernel issue the next stage's weight loads before the barrier; ROCm 6.2 has no programmatic-launch attribute, so fusion or persistent-kernel prefetch is the only route (`intake-3513`, `intake-3567`)."
  },
  {
   "owner": "handoffs/active/model-evaluation-queue.md",
   "task_text": "- [ ] **QWEN4-MTP-EHPROJ-PR33702-PORT-1** [non-inference] Forward-port llama.cpp PR #33702 (merge `a105b1924`; the MTP eh_proj input becomes one 2D matmul in `src/models/qwen4exp.cpp`, model-graph code only) as one commit on a lane branch cut from `champion/llama-cpp`, entering the candidate only by a merge into `champion/llama-cpp` (which resets its gates); v11, v12-unified and the S1 hip-fuse branch all lack it (`intake-3520`)."
  },
  {
   "owner": "handoffs/active/speculative-decoding.md",
   "task_text": "- [ ] **SPEC-VERIFY-CPU-SAMPLER-TIMING-1** [inference] Time the served verify sampler, which runs on the CPU in llama-server v11 (`server-context.cpp:2877`; only the draft top-k(10) is offloaded, `speculative.cpp:905-912 @ 32a68f07a`): full CPU sampler step at verify batch n_max+1 (T 1.0, top-k 20, top-p 0.95) on Qwen3.8-27B+DFlash2 np1 (MI210) and Qwen3.6-35B-A3B MTP (CPU 24T), plus logits device-to-host bytes and us per step from an existing trace; fold the result into `SPEC-GRAM.1` part (1) (`intake-3548`)."
  },
  {
   "owner": "handoffs/active/cpu-decode-roofline-program.md",
   "task_text": "- [ ] **MOE-TOPR-CORRECTION-KLD-PROBE-1** [inference] Run the offline CPU-only top-r expert-correction KLD probe on Qwen3.6-35B-A3B (no MI210 grant): base arm = a Q2-class routed-expert copy, high arm = Q4_K_M and Q8_0, masked so the router's top-r experts (r=0,1,2,3, plus a score-threshold arm) take the high copy; KLD on a fixed 10,240-token corpus against the A/A floor (`intake-3515`, `intake-3543`)."
  }
 ]
}
```
