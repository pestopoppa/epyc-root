# Hand the Dec 5 Stage-3 plan to the Dec 6 intake session for one combined plan

## What this plan does now

You want to review one combined Stage-3 plan. The newer intake is a cloud session: `session_01F1v5qAz9hAAsxmVrnavyrU`, branch `intake/20261206-dec6-brief`, intake-3574 to 3627. It cannot read this host's disk, so the handoff goes through GitHub:

1. **Push a handoff branch** `handoff/dec5-stage3-plan`, cut from origin/main, under `research/intake-stage3-handoff/dec5/`. It is not meant to merge to main. It contains:
   - `STAGE3-PLAN.md`: the full Part A/B payload; it validates against the stage3 session.
   - `PLAN-SUMMARY.md`: the rest of this file below, with D1–D4 and my corrections.
   - `.research-session.stage3.json`: the session with `stage: stage3` and the 21 steering rows.
   - `build_plan.py` and `render.py`, the generator scripts.
   - `STAGE12-REPORT.md`, the Stages 1–2 report (184 KB).

   The Stages 1–2 entries (intake-3513 to 3573) and the 19 dive write-ups are already on main at `c9c880b91`.
2. **Message the cloud session** with what the branch holds and the ask: review and audit the Dec 5 plan, fold it into its own Stage-3 plan as one comprehensive plan for you, and keep D1–D4 as already decided.
   - Messaging a cloud session needs **Remote Control on in this session**: type `/remote-control`, and I'll list it and send.
   - If you'd rather not, I'll write the message to a file for you to paste into that session.
3. **Stop the Dec 5 Stage 4 here.** No handoff writes in this session. My intake worktree stays until the combined plan lands, because its uncommitted stage3 session file is also in the handoff branch. The validator bug fix (correction 2) moves into the combined plan.

---

# The Dec 5 Stage-3 plan being handed over

## Context

You asked for a research intake of the Dec 5 brief: 25 URLs and 2 inline X threads, plus 19 steering notes. You also asked two questions: should we build harness adapters in-house (note 12), and how should the vLLM PDL Figure 3 be used on the kernel dashboard (note 1)?

Stages 1–2 are done and on origin/main (`c9c880b91`, merged as `5d731fe8a`):
- 61 new entries. 56 were checked against their primary source with 501 verified anchors.
- 32 deep dives, plus four follow-up waves on sources the dives turned up.
- The dives produced 81 candidate actions.

This plan files the immediate actions as handoff boxes, records everything else as monitor, knowledge-only or declined, and answers both questions. Nothing is written to any handoff until you approve.

The full machine payload is in `/mnt/raid0/llm/tmp/intake-20261205-dec5/STAGE3-PLAN.md`: Part A (operator review) and Part B (exact box text, briefs, dispositions for all 83 ledger rows, the 21 steering rows verbatim, and the JSON). It passes `validate_intake.sh --plan-file … --session-file .research-session.json` with exit 0. This file is that plan with your D1–D4 answers and my review corrections applied.

## Answers to your two questions

**Note 12, harness adapters in-house.** Adopt Hugging Face's published adapters first, and run a small local pilot on a corrected design. Per your D4, an exploratory Qwen4 box is filed, gated on the pilot.

The brief's cost inputs were wrong in four places:
- **Rollouts per step:** 3–5 groups of 8 per step, not 16×8; the live Qwen4 runs use 100 rollouts per step.
- **Token count:** the 8.6k–14.3k tokens are output per *solved* rollout.
- **Throughput:** the 201.9 tok/s MI210 figure is at 1K context. At 32K context it is 46.1 tok/s aggregate, so 120 Qwen4 steps take about **27–52 days per harness**, before any training time.
- **Base size:** the BF16 base is 113.65 GB, not 111.09 GB.

The pilot as written can't run:
- TRL's async GRPO trainer needs vLLM, NCCL and a second GPU.
- llama-server can't hot-load an adapter.
- Runtime `--lora` is forbidden in pinned serving.

So the pilot becomes a synchronous GRPO loop, with a preflight that first measures the CPU-vs-MI210 logprob drift and the adapter-swap time.

**Note 1, Figure 3 on the dashboard.** Reuse only its look. Figure 3 is an unscaled schematic and internally inconsistent; never quote its 160/740 as a saving.
- PDL has no ROCm 6.2 equivalent. The gfx90a substitute is fusion, or a persistent kernel that prefetches before its barrier.
- In our MI210 traces, 96–100% of back-to-back kernels start the moment the previous one ends, so the strip draws no gap or prologue bars. It shows measured start, duration, launch count and saved time.
- First fix the exporter drift: running `export_amd_ai_lab.py` today would drop 20 of the 28 levers. **This withdraws my earlier wrap-up advice to refresh the website by running that export.** No one runs it until `AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1` lands. The box's brief says so as a non-goal, and the drift test makes the export refuse to drop levers. The drift was found by reading the code; the script was not run.

## Work packets

| Packet | What it decides | Owner handoff(s) | Smallest deliverable | Stop rule |
|---|---|---|---|---|
| P1 | Harness adapters, and on which training loop | `harness-program.md` | Preflight JSON (logprob drift, swap seconds), then the pilot | Go only if gain ≥ +10 pp **and** paired-CI low ≥ +5 pp on 150 held-out tasks (D3) |
| P2 | How the dashboard shows fusion/launch levers | `engineering-hygiene-backlog.md` | Exporter drift fix, then committed trace pairs, then one measured strip (Wave 5 Ink2) | Strips only where a preserved before/after trace pair exists |
| P3 | Can the anchor gate run on the full index without corrupting it | `engineering-hygiene-backlog.md` | **Fixed in Stage 4** (correction 2) | Regression test plus a full-index run on a copy pass |
| P4 | What "bit-exact receipt" means across CPU thread counts and MI210 matrix rounding | `cpu-decode-roofline-program.md`, `autokernel-akx-program.md`, `kernel-champion-and-promotion.md` | Full-logit hash across 24/48/96 threads; keep-gate numeric classes; MMA-Sim on the MI210; verify-attention flush-to-zero probe | Split-KV fix only if the probe finds thread-count dependence |
| P5 | Which verified decode levers enter the Qwen4/MoE lanes | `model-evaluation-queue.md`, `speculative-decoding.md`, `kernel-champion-and-promotion.md`, `cpu-decode-roofline-program.md` | PR #33702 forward-port plus three cheap-gate measurements | Sampler <1% of step closes; boundary <1 µs closes; KLD futility look at 5,120 tokens |

P1, P2, P3 and P5 are independent, and P4's three lanes can run in parallel. Nothing touches the frozen v11 kernel store or the live stack.

## Boxes to add (17; each with a brief, written by `handoff_box.py add --brief`)

- **`harness-program.md`** › opencode-shell-integration:
  - `HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1`
  - `HARNESS-ADAPTER-PILOT-PREFLIGHT-1`
  - `HARNESS-ADAPTER-LOCAL-PILOT-1` (gate: preflight; done-when uses the D3 rule)
  - **new per D4:** `HARNESS-ADAPTER-QWEN4-OWN-RL-EXPLORE-1` [inference] NEEDS-OWNER: scope an own-harness Qwen4-35B-A3B RL adapter run (QLoRA, PLE on host, the pilot's synchronous loop) and project its 120-step wall time from the pilot's measured seconds-per-step. Gate: `HARNESS-ADAPTER-LOCAL-PILOT-1`. Done when: a feasibility note with measured per-step time and the projected 120-step wall time is recorded in the handoff.
- **`engineering-hygiene-backlog.md`** › amd-ai-lab-website-publication:
  - `AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1`
  - `AMD-AI-LAB-TRACE-RECEIPTS-1`
  - `AMD-AI-LAB-CHAIN-TIMELINE-1` (gated on both above)
- **`engineering-hygiene-backlog.md`** › repo-readiness-scorer: `INTAKE-ANCHOR-MARK-ORPHAN-FIX-1`, added and **ticked in Stage 4** (correction 2).
- **`cpu-decode-roofline-program.md`**:
  - `CPU-LOGIT-HASH-DETERMINISM-PROBE-1`
  - `CPU-FA-SPLITKV-NTH-INVARIANT-1` (gate: probe; correction 1)
  - `MOE-TOPR-CORRECTION-KLD-PROBE-1` (track moe-routing-tap-and-locality-measurement)
- **`autokernel-akx-program.md`** › autokernel-cross-workload-keep-gate:
  - `AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1`
  - `MMASIM-CDNA2-MI210-EQUIV-1` (kept per D1)
- **`kernel-champion-and-promotion.md`** › autokernel-champion-aggregate:
  - `FA-VERIFY-P-TAIL-FTZ-PROBE-1`
  - `QWEN4-HC-CHAIN-FUSION-SIZING-1`
- **`model-evaluation-queue.md`** › qwen-mtp-llamacpp-port: `QWEN4-MTP-EHPROJ-PR33702-PORT-1` (correction 1)
- **`speculative-decoding.md`** › speculative-decoding-mtp-refresh: `SPEC-VERIFY-CPU-SAMPLER-TIMING-1`

All targets are active non-pointer handoffs whose holds are launch-only. There are no new handoffs, so there are no new index rows.

## My review corrections (applied to the payload in Stage 4 step 1)

1. **Champion-branch rule** (ratified 2026-12-05). `QWEN4-MTP-EHPROJ-PR33702-PORT-1` and `CPU-FA-SPLITKV-NTH-INVARIANT-1` say only "the experimental branch". Reword both, in box text and briefs, to: *a lane branch cut from `champion/llama-cpp`, entering the candidate only by a merge into `champion/llama-cpp` (which resets its gates)*. Their brief `--where` entries become plain repo paths, without the "(experimental branch)" suffix, so the briefs compile.
2. **The validator bug is fixed, not boxed.** `write_anchor_marks` (`.claude/skills/research-intake/scripts/validate_intake.py:847-874`) leaves orphan child lines when it replaces a block-style mark; a full run corrupted 733 marks. Stage 4 does four things:
   - deletes the more-indented child lines;
   - adds the regression test in `.claude/skills/research-intake/scripts/tests/test_anchor_gates.py`;
   - memoises `machine_anchor._extract_text`;
   - then adds and ticks the box with its evidence.

## Decisions recorded

| | Decision | What Stage 4 records |
|---|---|---|
| D1 | Narrow intake-3573 claim 2 | `claim_corrections` record: the CDNA2 test compares raw bits (`tests/equivalence/test_amd_cdna2.py:8-17 @ b953d74`) |
| D2 | PHOTON (intake-3532) | Stays watch-only (M6) |
| D3 | Pilot go rule | ≥ +10 pp and paired-CI low ≥ +5 pp |
| D4 | Qwen4 RL | Exploratory box filed, as above |

## Not filed as boxes (83 ledger rows in total)

- **Immediate:** 34 rows go to P1–P5 (the 17 boxes above).
- **Monitor:** 26 rows go to M1–M8 as trigger prose, with no checkbox. These cover:
  - MoE Expert Correction hybrid (reopens only if the CPU KLD probe passes);
  - Ark attention routing;
  - NoteTaker memory;
  - code judges;
  - a GPU exact-sampler port (only if the CPU sampler takes ≥3% of the step);
  - PLE prefetch and PHOTON;
  - the Constellation audio bridge.
- **Knowledge-only:** 22 rows (K1–K3), including the TensorLean bug-class map and Hybrid-Recast, which stays unverified.
- **Declined:** 1 row, the GPU top-k census. Served verify sampling runs on the CPU, so its premise fell.
- **Entry dispositions:** 31 integrated, 16 monitor, 13 knowledge-only, 1 declined (nvdriver, low relevance).

## Stage 4 steps (on approval)

The intake agent runs steps 1–5 in lane worktree `/mnt/raid0/llm/worktrees-cow/worktrees/root-intake-20261205-dec5`. I review and commit.

1. Apply corrections 1–2 and D1/D4 to the generator (`/mnt/raid0/llm/tmp/intake-20261205-dec5/stage3/build_plan.py`, `render.py`). Regenerate `STAGE3-PLAN.md` and re-run the plan validator to exit 0. Its SHA-256 becomes the approved `plan_sha256`.
2. Fix `write_anchor_marks` and add the regression test. Run `pytest .claude/skills/research-intake/scripts/tests/test_anchor_gates.py`, then a full `--check-anchors --write-marks` on a **copy** of the index, which must leave `validate_intake.sh` at exit 0.
3. Write the 17 boxes with `handoff_box.py add … --brief --brief-author intake`. Every brief must compile (`brief.py compile <ID>` exit 0). Tick `INTAKE-ANCHOR-MARK-ORPHAN-FIX-1` through the tick writer, with the test command and rc as evidence.
4. Fill entry updates on the 61 entries (`handoffs_updated`, `integration_disposition`, `disposition_evidence`, the D1 `claim_corrections`) as targeted text edits, never a YAML round-trip. Reconcile the steering ledger to the plan's 21 rows. Persist `stage3_filing` with `plan_sha256`.
5. Run `python3 scripts/research/intake_dive_digests.py --ids 3513-3573` and commit the digest. Run `compile_sources.py` read-only and confirm all 19 dive `.md` files show up.
6. Main session: review the diff against this plan, commit with `scripts/git/commit_paths.py` naming the files, and push with `serialized_push.py`. Then remove the intake worktree with `worktree_gate.py remove`.

## Verification

- `bash scripts/validate/validate_intake.sh` exits 0, and `--plan-file STAGE3-PLAN.md --session-file .research-session.json` exits 0 with the persisted `stage3_filing`.
- `python3 scripts/handoffs/index_state.py --check` exits 0, and the diff-scoped box lint passes for the 17 new boxes.
- `pytest .claude/skills/research-intake/scripts/tests/test_anchor_gates.py` passes. A full-index write-marks run on a copy changes no lines outside the rewritten marks.
- `git diff --stat` touches only the 7 handoffs, the briefs, `research/intake_index.yaml`, `.research-session.json`, the digest, `validate_intake.py` and its test.
- Report: files changed, new box count (17), checkbox flips (1), declines (1), validator status.
