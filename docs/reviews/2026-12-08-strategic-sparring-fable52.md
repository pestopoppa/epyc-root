# Strategic Direction Review — Isolated Sparring Report (2026-12-08)

**Participants:** Gemini 4 Neon (coordinator, repo-embedded) × Fable 5.2 `xhigh` (isolated external sparring partner, instantiated outside `epyc-root` with zero project `CLAUDE.md`/hooks/MCP loaded; read-only access over `epyc-root`, `epyc-orchestrator`, `epyc-inference-research`).  
**Methodology:** 4-turn evidence-grounded adversarial dialectic under the `research-depth` discipline (`intake-3718` / `vtrivedy/skills/research-depth/SKILL.md`), including one explicit first-principles round (Turn 3) and one narrow factual follow-up + sign-off (Turn 4).  
**Agent specification record:** [`2026-12-08-strategic-sparring-fable52-agent.md`](2026-12-08-strategic-sparring-fable52-agent.md).  
**Status:** Draft report for operator review — no handoffs, flags, or production artifacts were modified.

---

## Executive Cut (`research-depth` compressed)

This review converged on **one governing law, two actions, one freeze, and two operator decisions**.

### One Law (replacing checkbox burn-down)

> **Admit work only if an oracle its author did not write can return a verdict within the cycle, and score verdicts returned — kills included.**

*Diagnostic:* **A track whose kill rate approaches zero is not being measured.** Implementation is now cheap to write and expensive to own (96-commit deploy lag, 203/250 flags default-off, fork 2,939 commits behind upstream). Without an author-independent oracle returning verdicts inside the working cycle, high execution velocity converts backlog debt into **shelf debt**.

### Two Actions (next 14 days)

1. **Establish the first external anchor — unmodified-upstream baseline first, then one public PR.**
   - **Sequence matters:** Run the unmodified-upstream `llama.cpp` (`origin/master`, currently `0a59041a3`) paired baseline **before** selecting/pushing the first PR. Because the fork is `899` commits ahead and `2,939` behind upstream (`handoffs/active/amd-upstream-contribution.md:70`), upstream may have already closed part of the gap; that paired measurement is the first verdict the kernel track has not written for itself.
   - **CPU path (build-unblocked today, PR needs real work):** Host has `gcc 15.2.0` and `cmake 3.28.3` against upstream `CMake 3.14...3.28` with zero ROCm dependency. Note that the #1 CPU PR candidate (`AVX-512 quantize_row_q8_K`) is *unblocked*, not *ready* (`docs/reports/amd-upstream/cpu-candidates.md:32-37`): the 6.3× microbench exists only in a commit message (no receipt, no e2e number, no travelling test), bit-identity relies on a GCC-only `fp-contract` attribute against upstream's LLVM CI, and upstream already has `quantize_row_q8_K_vnni` at `ggml-cpu/amx/mmq.cpp:392`.
   - **GPU path (ROCm version gate):** Bare host `/opt/rocm` is `6.2.4`, hard-blocked by `origin/master:ggml/src/ggml-hip/CMakeLists.txt:54-56` (`VERSION_LESS 6.3 FATAL_ERROR`). Unblocking clean upstream MI210 measurement and the selected `SET_ROWS` PR (which also needs a small-`n_rows` dispatch gate to avoid the `+3.84%..+50.40%` regression at `n_rows=512`, `amd-upstream-contribution.md:39-41`) requires either a verified ROCm `6.3+` container userland (Docker is installed on host; KFD ABI compatibility unverified here) or a host ROCm upgrade.
   - Record protocol IDs on all new receipts and clean up unreceipted/above-ceiling public figures flagged in `docs/reports/amd-upstream/article-claim-ledger.md:20,73`.

2. **Stand up one single-model serving instrument on one device with a Day-14 kill gate.**
   - Keep **one** champion model continuously serving on **one** device on `184b8c93f` (leaving the other device free for kernel waves — e.g., CPU `4×24T` quarters leave MI210 clean for S1), fed by **one** recurring real workload the operator currently spends cloud tokens on.
   - This directly bridges `MEASUREMENT.md:662` (`INSTRUMENT-CLASS-1`: bench numbers are never serving numbers) and replaces synthetic routing benchmarks with real observable failure counts from the tap.
   - **Day-14 readout:** real request count and verifiable failure rate. **Zero real requests ⇒ archive the local orchestration north star cleanly.**

### One Freeze (stop converting backlog debt into shelf debt)

- **Freeze all default-off, caller-less `epyc-orchestrator` implementation** (`routing-program`, `autopilot-program`, and non-relaunch-critical items) until Action 2 produces live requests and verifiable failure headroom.
- *Direct corollaries of the law + this freeze:*
  - **Void `UFH-13`** (`TE-pilot`, `TE-5`, `TE-6`), strip the dead Prop. 6 / AutoPilot / 2nd-MI210 dependency chain from `handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md`, and do not register a synthetic replacement.
  - **Close boxes in frozen programs by decline only**, never by writing unexercised shelf code.
  - **Do not convert daily `research-intake` into new orchestrator rows** (preserve intake's high-ROI 4-wave breadth for hardware-gated tracks only).
  - *(Note: the directed kernel loop is not frozen — it already has an author-independent hardware substrate and needs an external anchor/exit via Action 1, not a brake.)*

### Two Operator Decisions Required

1. **Demand / identity call:** Name the **one** real recurring workload for Action 2's 14-day serving test — *or* explicitly retire the local orchestration north star now and run `epyc-root` unambiguously as an independent AMD inference systems lab.
2. **External-anchor path:** Authorize starting Action 1 immediately with an unmodified-upstream **CPU** baseline on bare host (`gcc 15.2` / `cmake 3.28`), and decide whether to unblock the **MI210** upstream baseline + `SET_ROWS` PR via a ROCm `6.3+` container probe or a host ROCm upgrade.

---

## What Is Now Established That Was Not Before (Evidence Ledger)

### 1. `UFH-13` as frozen is structurally dead code, and its gating chain has no mechanism
- **A2 ≈ A1 by construction:** `RI-18c` (`88d885c6`) removed the MemRL Q-gated review hook from all five call sites (`/chat` and `/v1`). A2's sole surviving trigger is `quality_escalation` (`epyc-orchestrator/src/api/routes/v1_escalation.py:23-39`, `src/api/routes/chat_pipeline/stages.py:87-91`), which delegates to `_detect_output_quality_issue` (`src/classifiers/quality_detector.py:47-93`). That detector returns `None` for any output under 20 characters and otherwise checks only n-gram repetition loops, garbled short lines, or near-empty text after prefix stripping. All `395/395` frozen MMLU-Pro + GPQA items end `"Answer with the letter only"`, and `frontdoor` runs `disable_thinking: true` (`model_registry.yaml:7858`). Any A2 escalation on the frozen suite is an accidental formatting artifact uncorrelated with correctness.
- **Phantom Q-store dependency:** Neither `v1_escalation.py`, `stages.py`, nor `direct_stage.py` reads `q_value` or `hybrid_router`. The Dec 1 `TE-pre-A2` manifest freeze (`thesis-experiment-orchestrator-vs-strongest-model.md:130`) documented deleted code and a nonexistent Prop. 6 Q-store confound. Consequently, the gating chain `UFH-13 ← AutoPilot retrain ← 2nd MI210` (`thesis doc :15-18,:33`; `CURRENT-CAMPAIGN.md:35`) has no code mechanism behind it.
- **Minimal-stack answer:** Mechanically, `UFH-13` never required the full 20-role fleet (`--transport v1` hits `/v1/chat/completions` touching only `frontdoor` and `architect_general`), *but* running it even minimally would return a scientifically void verdict misread as evidence about routing.

### 2. Orchestrator velocity is accumulating unexercised shelf debt — and targets a structurally blind layer
- **Shelf inventory in `epyc-orchestrator` (`165` commits on `origin/main` since Dec 1):** `logs/deployed_code_ref.json` (`9701689c`) lags `origin/main` by `96` commits; `203` of `250` `FeatureSpec` flags default OFF in code; `URE-1` (`src/routing/uncertainty_escalation.py`, `1,926` LOC) has one call site (a default-off shadow emit at `routing_decision.py:666`); `TD-34` (`src/routing/reasoning_action.py`, `481` LOC) has zero importers outside `src/routing/__init__.py`; and `docs/design/stack-change-post-v11-qwen4-bundle-20261207.md §0` notes 4 of 6 non-kernel components still lack callers or toggles.
- **Indicative kill-rate asymmetry (rough commit-subject grep since Dec 1):** `epyc-root` verdicts split `22` KEEP/ADOPT against `26` DROP/REVERT/NO-GO/REJECT, whereas `epyc-orchestrator` shows `7` negative verdicts across `165` commits alongside `38` citations of self-authored `pytest PASS`.
- **Client-mode blindness + single-model ceiling:** `v1_escalation.py:23,47-52` explicitly documents that failure-driven escalation is not reproduced on `/v1` because in client tool mode (OpenCode's mode) tools execute in the client, so the orchestrator never observes tool failures. Meanwhile, `Qwen4-35B-A3B` alone resolved `93.43%` of a single-shot 198-task coding suite at `13 s` mean (`epyc-inference-research@f431f4287:data/c26-campaign-20261207/HARNESS-QWEN4-SAMPLER-AB-1.json` — suite difficulty unidentified and no 125B baseline on disk).

### 3. The kernel track's real "dent" lacks an external anchor
- **Fork-relative only:** `docs/reports/amd-upstream/article-claim-ledger.md:20,73,109` confirms **zero** measurements of unmodified upstream `llama.cpp` exist on this MI210; no GPU receipt carries a protocol ID; the fork base (`a8dc0e326`, 2026-07-16) is `899` commits ahead and `2,939` behind `origin/master` (`amd-upstream-contribution.md:70`); and one published figure (`1,517.6 GB/s` Q8eq) exceeds the measured `1,433.34 GB/s` achievable HBM ceiling (physical: `1,160.5 GB/s`). Plain `27B` decode from first fork build to `v11` moved `28.69 → 36.57–40.51 t/s` (`article-claim-ledger.md` A11, incomplete); the largest multiples live in long-context, concurrency, and speculative regimes.
- **Why the enduring dent is the receipted methodology & negative-results ledger, not individual kernels:** Individual kernels perish across model generations (`Qwen3.6` `609` → `Qwen4` `2,333` launches/tok, `model-evaluation-queue.md:241,245`; `hc_*` Q8 floor was an upstream port `#33685`, `quantization-and-low-bit.md:321`). What endured — and what is genuinely rare in the open ecosystem — is the **directed-wave, fixed-hardware-slice, cheap-gates-first methodology** (`progress/2026-12/2026-12-04-claude-ceremony-cut.md`) that characterized and cut Qwen4's decode bottleneck in days (`74 → 98 t/s`, `2,333 → 994.5` launches/tok) while killing roughly half of candidates with receipts, in a repo where every autonomous search/belief/optimization loop in `holds.yaml` is held (with empirical failure documented for `Vidya` at `0.33%` yield / `194K` LOC and the `73/123` NOOP prep loop). Until anchored against unmodified upstream and backed by at least one public PR under review, however, that ledger remains a private notebook.

---

## Explicit Caveats & Preserved Disagreements

### Caveats retained (no overstatement)
- **"Nothing is serving"** rests on a single Dec 8 `ps` snapshot plus stale logs (`epyc-orchestrator/logs/progress/` ends `2026-11-19`, `llama-server-8074.log` ends `2026-10-11`); `v11` Step 9 `verify_serving.sh` passed on Dec 3, and any alternate `v11` runtime log path was not closed.
- **Hardware oracle caveat:** In the kernel loop, the hardware substrate is author-independent, but the benchmark gates themselves remain fleet-authored and fork-relative until Action 1 lands.
- **Unaudited scope:** The Dec 8 Colab Ultra 20x drafter/KV-compressor backlog (`P4`/`P9`) was not audited in this session and is not presented as verified.
- **Kill-rate counts** are indicative commit-subject greps, not audited claim-tuple ratios.

### Preserved disagreements between sparring partners
1. **Self-bootstrapping local workload ("Identity III"):** Gemini 4 Neon views offloading verifiable slices of the operator's own lab workflow onto local models as a plausible long-term bridge between local serving and real demand. Fable 5.2 views it strictly as an *instrument* (to turn bench claims into serving claims under `INSTRUMENT-CLASS-1`), not an identity — noting zero receipts on disk, compounding error across multi-step chains (`0.9343^10 ≈ 48%`), silicon contention with ABBA runs, and risk of automating ceremony. Both agree Action 2's Day-14 kill gate settles this empirically.
2. **`Qwen4-35B-A3B` as next frontdoor:** Gemini 4 Neon treated `Qwen4-35B-A3B` as the de facto incoming frontdoor based on Wave 38/39 and the Dec 7 stack bundle. Fable 5.2 correctly notes this is a forecast, not a recorded decision: `model_registry.yaml` has zero `Qwen4` entries and no `MMLU-Pro`/`GPQA` or paired thinking-on/off quality run exists on disk.

---

## Dialectic Arc Summary (What Moved Across 4 Turns)

| Turn | Key Shift |
|---|---|
| **Turn 1** | Fable 5.2 refuted Neon's opening "minimal `UFH-13`" and "3.4× BW eroded the gap" hypotheses by proving A2 is dead code post-`RI-18c`, no Q-store read exists on `/v1`, and `d = DS_A2/DS_A0` is speedup-invariant; proposed a single A1 pass (`A0 × A1` 2×2 on the frozen 395). |
| **Turn 2** | Neon verified & conceded Turn 1, then attacked Fable 5.2's 2×2 proposal (`disable_thinking: true` confound + closed-book MC blindness) and flagged flag-off shelf inventory. Fable 5.2 **killed its own 2×2**, proved the 96-commit deploy lag / 203/250 default-off flags / client-mode blindness / `Qwen4` 93.43% ceiling, and proposed the 14-day cut + steelman kill criterion. |
| **Turn 3** | Commanded first-principles round. Neon proposed the Bitter-Lesson split, 3 identities, and the "implementation is free; falsification & demand are scarce" paradox. Fable 5.2 sharpened the paradox into the **external-oracle + kill-rate law**, identified the receipted methodology ledger as the true dent, and surfaced the **major surprise**: zero unmodified-upstream baselines exist on MI210 (`2,939` commits behind upstream; `ROCm 6.2.4` vs `6.3`). |
| **Turn 4** | Neon verified host upstream buildability (CPU unblocked today on `gcc 15.2`/`cmake 3.28`; GPU blocked at `ggml-hip/CMakeLists.txt:55` with Docker present). Fable 5.2 audited `cpu-candidates.md` (`quantize_row_q8_K` GCC-only attribute + upstream `quantize_row_q8_K_vnni`), stripped overstatements, and compressed the final report to pass `research-depth`'s closing test (1 law, 2 actions, 1 freeze, 2 decisions). |

---

## Operator Rulings Addendum (2026-12-08)

Following review of this report, the operator recorded the following execution rulings:
1. **Unmodified-upstream CPU baseline (`P-UPSTREAM-CPU-1`):** Authorized immediately — binary pre-built from `origin/master@0a59041a3` (build `13112`, zero GPU links) and coordinated with S2 via `AMD-UP-CPU-BASE-1` (`/mnt/raid0/llm/tmp/upstream-cpu-baseline-20261208/COORDINATION_S2.md`).
2. **2nd MI210 + ROCm ≥ 6.3 maintenance window:** Delegated to the host filesystem agent via [`docs/runbooks/2026-12-08-filesystem-agent-gpu2-rocm63-handoff.md`](../runbooks/2026-12-08-filesystem-agent-gpu2-rocm63-handoff.md).
3. **2× MI210 stack topology:** `MI210 #0` hosts the always-resident frontdoor/worker (`Qwen4-35B-A3B` Q8_0, reasoning budget as specialist knob); `MI210 #1` acts as a **dynamic on-demand GPU slot** loading/unloading vision/OCR, speech, cross-family/dense verifiers, future fine-tuned models, or benchmark runs without disturbing `MI210 #0`. `DeepSeek-V4.1-Flash` on EPYC CPU serves as `architect_general`.
4. **No local quality re-run:** Public online quality benchmarks for `Qwen4-35B-A3B` vs. `Qwen3.8-27B` / `Qwen3.8-Flash-Next` / `DS41F` suffice; do not queue local re-runs.
5. **Immediate flag triage (keep/fold/retire policy):** All `195` effective-OFF `FeatureSpec` flags on `epyc-orchestrator@origin/main` triaged in [`2026-12-08-orchestrator-flag-triage.md`](2026-12-08-orchestrator-flag-triage.md) (`A1=23`, `A2=10`, `B=13`, `C1=97`, `C2=36`, `C3a=9`, `C3b=7`); Bucket C flags stay default-OFF for selective future tuning, folding, replacement, and eventual retirement rather than blind immediate deletion.

