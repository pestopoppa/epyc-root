<!-- RATIFIED by operator 20260730T103218Z — see RATIFICATION_LEDGER in the apply bundle.
     Applied via apply_v2.sh --apply; delta record: artifacts/operator/measurement-v2-draft/RATIFICATION_LEDGER.md.
     Every semantic difference vs v1 is enumerated in RATIFICATION_LEDGER.md in this directory.
     Amendments: human-only, PR-reviewed, append-or-version. The autopilot may READ, never edit. -->

# MEASUREMENT.md — How numbers become claims in this project

**Purpose.** Every optimization decision rests on a measurement. This file defines the *only*
sanctioned ways to produce a performance or quality number and the grammar for citing one. A
number that does not cite a protocol from the registry below is an **observation**, not a claim,
and MUST NOT gate a keep / revert / deploy / promote / buy / close decision.

**The one rule:** *A claim = (metric, protocol-id, n/reps, date, host-attestation ref).*
Everything else exists to make that rule cheap to follow.

**Document layout (v2).** This core file holds the constitution: claim grammar, metric scoping,
protocol index, noise table, governance, and retroactivity. Full normative protocol text lives in
seven annexes in `measurement/protocols/`, which carry the SAME trust boundary and amendment rules as this
file — they are the constitution, filed by family or instrument class, not commentary on it. Daily-use guidance for
sessions is the digest at `agents/shared/MEASUREMENT_POLICY.md`; when in doubt, this file and its
annexes win.

## 1. Metric scoping — task_rate vs tokens/s

Two speed metrics coexist; each is authoritative in its own scope and MUST NOT be substituted
for the other:

- **`task_rate` (tasks / eval-wall-hour, higher-better)** is the **autopilot objective axis**
  (`P-SPEED-OBJ`, per findings-05) and the only speed metric for whole-system / cross-device
  decisions where tokens are not commensurable across arms (different models, tokenizers, or
  devices — e.g. `P-SHED-1`). Noise reference CV ≈ 9.1%: all rate claims go through the
  non-inferiority / improvement e-process, never a single trial. `speed_metric_mode` /
  `protocol_id` journaled.
- **tokens/s (prefill or decode, higher-better)** is the **instrument-level metric** for
  individual model / kernel / configuration benchmarks (`P-BENCH-*`, `P-GPU-1`). Within those
  protocols t/s is fully decision-grade. The v1 phrase "t/s retained as host-health telemetry
  only" applies ONLY inside the autopilot objective scope — it does not demote t/s claims
  produced under a bench protocol.

Reviewer decision-quality metrics (FA, FR, yield, CR, agreement) are scoped to `P-REV-1` and
gate reviewer configurations only, never a model-quality (T0–T3) axis; reviewer latency,
throughput and token cost stay under `P-AB-1` / `P-SPEED-OBJ`.

Metric direction MUST be stated wherever ambiguous (`higher-better` / `lower-better`) —
confirmed-direction errors have burned debugging time before (CLAUDE.md §Debugging).

## 2. Protocol registry (index)

Full normative text: **B** = `measurement/protocols/bench-cpu.md`, **Q** =
`measurement/protocols/quality-eval.md`, **G** = `measurement/protocols/gpu-cross-device.md`,
**K** = `measurement/protocols/kernel-research.md`,
**S** = `measurement/protocols/speech.md`,
**D** = `measurement/protocols/determinism-parity.md`,
**V** = `measurement/protocols/divergence.md`.
Status: ✅ ratified, 📋 staged (operator-apply).

| Protocol | Scope | Metric (direction) | Status | Annex |
|---|---|---|---|---|
| P-BENCH-1 | Canonical single-instance CPU decode (llama-bench) | decode t/s (↑) | ✅ | B |
| P-BENCH-PREFILL-1 | Canonical single-instance CPU prefill | prefill t/s (↑) | ✅ 2026-07-24 (+07-25 amend) | B |
| P-BENCH-2 | Multi-instance / aggregate, production-shaped | aggregate decode t/s (↑) | ✅ | B |
| P-BENCH-3 | Batched/slot decode (`-np N` sweep) | aggregate + per-stream decode tok/s (↑) primary, per §1; p50/p95 latency (↓); tasks/h retained secondary | ✅ | B |
| P-BENCH-4 | Single-instance server-native spec-dec (FG-4b) | decode t/s (↑) | ✅ (+affinity superseding amend) | B |
| P-BENCH-PLACEMENT-1 | CPU affinity / NUMA memory policy / mmap mode / instance count / slot concurrency | aggregate + per-stream decode tok/s (↑) | ✅ 2026-07-30 | B |
| P-QUAL-T1 | Autopilot trial-gate quality (production instrument card) | suite score | ✅ | Q |
| P-QUAL-PROMO | Promotion / generalization quality | e-value | ✅ | Q |
| P-AB-1 | Orchestrator A/B (routing, prompts, features) | paired effect | ✅ | Q |
| P-CAL | Verifier/answer calibration | ECE (↓) / AUROC (↑) | ✅ 2026-07-23 · ⚠️ decision uses SUSPENDED 2026-09-16 (spec-dec contamination; pending EV-CONF-2) | Q |
| P-PAIRED | Paired A/B significance verdict (McNemar) | verdict (not delta) | 📋 staged 2026-07-23 | Q |
| P-SMOKE-1 | Sanity check — unblocks work, gates nothing | pass/fail | ✅ | Q |
| P-SPEED-OBJ | Autopilot throughput objective | task_rate (↑) | ✅ | §1 above |
| P-REV-1 | Reviewer decision calibration: keep / revert / deploy / promote of a reviewer configuration | FA (↓), FR (↓), request-evidence yield (↑), CR (↑), Cohen's κ (↑) with abstention rate | ✅ 2026-12-07 | appendix |
| P-GPU-1 | MI210 GPU canonical throughput | t/s (↑) | ✅ 2026-07-19 | G |
| P-SHED-1 | Cross-device shed trade (CPU→GPU displacement) | net task_rate (↑) | ✅ | G |
| P-DFLASH-LINEUP-1 | DFlash lineup enablement (per-lane) | acceptance + t/s ratio (↑) | ✅ 2026-07-25 | G |
| P-AK-SEARCH-1 | Kernel-candidate search inside experimental worktrees, per-backend | search verdict — **not a claim**; direction carried per record | ✅ 2026-08-03 | K |
| P-STT-1 | STT transcription correctness: corpus, normalization, match rule | WER % (↓) — **not a claim** without its owning release protocol | ✅ 2026-08-03 | S |
| P-STT-2 | STT speed: real-time factor, latency, throughput | RTF (↓), first-token latency ms (↓), throughput (↑) | ✅ 2026-08-03 | S |
| P-STT-3 | Speech memory stability and audio-input identity (backend-agnostic) | verdict — **not a claim** | ✅ 2026-08-03 | S |
| P-STT-REL-1 | whisper_stt release decision rule | verdict — **not a claim** | ✅ 2026-08-03 | S |
| P-TTS-1 | TTS text/audio identity, deterministic and numerical checks | verdict — **not a claim** | ✅ 2026-08-03 | S |
| P-TTS-2 | TTS intelligibility/quality proxy with a human-independent floor | round-trip WER % (↓) | ✅ 2026-08-03 | S |
| P-TTS-3 | TTS speed: first-audio latency, RTF, throughput | first-audio ms (↓), RTF (↓), throughput (↑) | ✅ 2026-08-03 | S |
| P-TTS-REL-1 | qwentts_tts release decision rule | verdict — **not a claim** | ✅ 2026-08-03 | S |
| P-PARITY-1 | Greedy-output parity between two decode configurations (spec-dec type/depth, KV type, kernel route, drafter, batching mode) | per-prompt PASS/FAIL + first-differing generation-token index — **not a claim** below n=5 prompts, and **never** an aggregate pass rate | 📋 staged 2026-08-23 | D |
| P-NONDET-1 | Run-to-run non-determinism detector (N >= 10 identical calls in ONE process) | bit-identical / not; max abs Δ across repeats (↓) | 📋 staged 2026-08-23 | D |
| P-SERVE-SEL-1 | Text-LLM serving-selection load-sweep A/B: selection-policy arms on a single-instance saturating tier, TTFT-bound, orchestrator in the loop (`instrument_class=serving`) | TTFT-SLO attainment per block (↑); realized quality non-inferior (per-suite quantum) | ✅ 2026-09-26 | Q |
| P-DOCPARSE-1 | Document-parser comparison on the 200-PDF OpenDataLoader corpus: LiteParse vs OpenDataLoader as the born-digital fast path, paired by document | per-document `overall` (↑), 95% paired bootstrap; median latency gate (↓) in the ADOPT clause | ✅ 2026-11-08 | Q |
| P-SERVE-1 | Kernel-champion serving A/B instrument: fresh `llama-server` launch per sample under the role's registered production recipe, paired ABBA, with its serving floor, serving gate and headline admissibility (`instrument_class=serving`, unit = process) | aggregate decode tok/s (↑); effect = median(candidate)/median(anchor) − 1 against a process-unit floor | ✅ 2026-11-19 | K |
| P-KLD-1 | Teacher-forced next-token distribution divergence between a named reference R and candidate Q of the same model (quantization/codec, precision swap, kernel/route, KV type, graph change); on a MoE, codec attribution requires a route-pinned R×Q cell | mean KL(R‖Q) nats (↓) with a source-cluster bootstrap CI; ln PPL ratio and top-1 agreement secondary — **not a claim** without a declared estimand, and **never** against a universal band | ✅ 2026-11-22 | V |
| P-MEMEVAL-1 | Memory-on vs memory-off long-context recall at a fixed reader (M-12): instrument T = Tulving 200ch/100K (deterministic scorer), instrument B = BEAM 128K (nugget judge, judge != reader, fixed across arms); prompt-matched arms, no truncation rule | T: five-bin Simple Recall Score incl. bin 0 (↑); B: BEAM fold, abstention excluded (↑) | ✅ 2026-11-26 | Q |

## 3. Claim grammar & examples

- ✅ `frontdoor decode 40.22 tok/s per-stream, spec-dec on (draft-mtp n_max 4), arm A2 [P-BENCH-PLACEMENT-1, n=3, 2026-07-30, attest epyc-inference-research/data/numa_placement/20260730-P-BENCH-PLACEMENT-1/prodopt_results.txt]`
  <!-- Replaced 2026-07-30. The prior exemplar, `frontdoor decode 27.06 t/s
  [P-BENCH-2, n=5, 2026-04-26, attest a3f2]`, was the NUMA_NODE0-arm figure from the
  2026-04-17 head-to-head, invalid twice over: it predates the 2026-04-24 NPS4 reboot
  (when `0-47,96-143` genuinely was one NUMA node) and its source CSV records
  `spec == "baseline"`. The replacement is deliberately a PRODUCTION-RECIPE figure
  (spec-dec on), not a baseline. Grammar note: ✅ marks the FIELDS as complete; rep
  adequacy for a decision is still judged by the owning protocol's reps rule — this
  n=3 figure is an anchor; effect claims against it need reps per P-BENCH-1. -->
- ✅ `config 9bd1 confirmed +2q on core_v2 [P-QUAL-T1/seq-v1, E=24.3, k=5, 2026-06-20]`
- ✅ `4/5 toolrunner sentinel pass [P-SMOKE-1, 2026-07-11]`
- ❌ `+17% with EP flags` (no protocol, no reps — this exact claim later collapsed to +1.6%
  under P-BENCH-1)
- Comparisons only within a protocol + instrument version. Cross-protocol comparisons are
  analysis, labeled as such.
- **Category (required)**: every reported measurement declares exactly one of
  `category=OPTIMUM` · `category=BASELINE` · `category=CANDIDATE`.
  - `OPTIMUM` — the best configuration AVAILABLE for that model/role. If no
    speculative draft path exists for the model, the unaccelerated run IS its
    OPTIMUM (e.g. Qwen3-Next-80B-A3B `--spec-type none`); such a row is a headline
    row, NOT a baseline.
  - `BASELINE` — an optimization the model HAS, deliberately switched off.
    Diagnostic only. Appears only under *Addendum — baselines*. Never a headline.
  - `CANDIDATE` — measured, not adopted. Must be labelled so it is never mistaken
    for what production runs.
  An unlabelled measurement is not decision-grade.
  ✅ `ingest_long_context decode 10.12 tok/s, category=OPTIMUM (no draft path exists;
  spec none is optimal) [P-BENCH-1, n=5, 2026-07-31, attest …]`
  ❌ `frontdoor decode 24.92 tok/s, spec-dec off` (no category; reads as a headline,
  is a BASELINE)
- **Instrument class (required)**: every reported measurement declares exactly one of
  `instrument_class=serving` · `instrument_class=bench`. An **absolute** number — a headline, a
  rate, an operating-point or a capacity claim — may be quoted only from the `serving` class, the
  instrument running the role's registered production recipe. A `bench` number is admissible for
  build-vs-build A/B **on its own surface** and is **inadmissible as an absolute headline**. A
  comparison whose two sides carry different classes is **REFUSED, not caveated**. Normative text
  and evidence: **INSTRUMENT-CLASS-1** (appendix).
  ❌ `champion single-stream GPU decode 31.0 tok/s` — a `tg128` bench figure quoted as a rate; the
  production recipe measured 79.25 tok/s on the same build the same day (2.5× understatement)
- **Null declarations (required)**: *"no effect"* unqualified is not a permitted claim. A negative
  result states the effect sizes its power excludes AND cites a positive control, asserted in both
  directions, proving the mechanism reached the system under test. Lacking either, the result is
  recorded as `untested` and is not a negative. Normative text: **BOUNDED-NULL-1** (appendix).
- **Reviewer calibration (`P-REV-1`)**: `reviewer FA x% (k/n_bad), FR y% (k/n_good), FA/FR r,
  yield z% (k/n_re), CR c% (k/n_multi), kappa K, abstain a% (k/n_attempted), confusion
  TP/FP/FN/TN (n=N/arm, corpus rev-<id>@<hash8>, gold=<source>/v<ver>,
  reviewer=<model>/<quant>/gbnf=<on|off>, grader=<model>, rubric=v<r>, mode=<shadow|live>)
  [P-REV-1/<instrument-ver>, YYYY-MM-DD, attest <id>]`
  ❌ `reviewer catches 95% of bugs` (no instrument, no n, no protocol, and does not say whether
  the cause of the defect was identified)
- Per-protocol grammar extensions (e.g. `P-PAIRED` verdict rows, `P-SHED-1` f/stress fields)
  are defined in each protocol's annex entry.

## 4. Standing noise & resolution table (update on instrument change)

| Quantity | Value | Source |
|---|---|---|
| T1 quality quantum / MDE | 0.0698 / 2 flips (≈4.7pp) | findings-01 §1 |
| Per-suite quantum | `1 / n_suite` (formula) | eval_tower per_suite_counts |
| Speed/rate noise | CV ≈ 9.1%, outliers to −27% under host drift | journal 714–776 |
| Host-throttle signature | multi-day uptime −60%+; drop_caches+rewarm restores | `feedback_host_throttle_check` |
| Practical BW anchor | 460 GB/s aggregate; 4.79 GB/s/thread | roofline findings.md |
| Tool-use sentinel resolution | 0.2 (n=5); advisory band −0.2..−2.9; hard-fail ≤ −3.0 | safety_gate.py `TOOL_USE_CATASTROPHIC_REGRESSION` |
| Serving `p95_dev` floor, GPU `qwen3.8-27b-q8-gpu-dflash2-np4`, **unit = process launch** | 6.596% (n=24); n=10 bootstrap spans 4.200–7.821% | `data/ak-r2358-shim-serving-2026-09-08/` |
| Dispersion by unit, one host one day: within-session (**arm**) / between-session (**process launch**) | sd 0.501% / 2.793% — floor ~13× coarser | `data/inf70-retest1-2026-09-08/` |
| Between-launch `p95_dev` vs concurrency, np = 1 / 2 / 4 / 8 | 0.44% / 1.60% / 3.33% / 1.82% | `data/ak-champion-maxperf-2026-09-08/` |
| Reviewer rate resolution, **unit = decision** (CR: candidate) | `1 / denominator` of that rate | `P-REV-1` |
| Reviewer CR inflation caveat, **unit = candidate** | CR ≈ 81% reachable at near-random accuracy | intake-837 |

**Every row here names its `unit`, or it is not a gate input** (FLOOR-UNIT-1). The six pre-2026-09-08
rows do not yet carry one: they are retained exactly as written and MUST NOT be substituted for a
floor at a different unit until each is re-derived with its unit recorded. Re-deriving them is
measurement debt, not a licence to guess which unit was meant.

## 5. Governance

- **Amendments**: human-only, PR-reviewed, append-or-version — protocols are never silently
  edited. An amendment appends to the owning annex file and adds a one-line entry to the
  CHANGELOG block at the end of this core file. Superseding amendments name what they supersede.
- **Trust boundary**: this file, its agent digest (`agents/shared/MEASUREMENT_POLICY.md`), its
  `protocols/` annexes, the era registry, the eval tower, and scoring contracts are read-only for
  autonomous optimization processes (program.md). The digest is inside the boundary: it restates
  the rules, so amending it amends them, and it changes only by operator-run ratification.
- **Quality denominator (ETR-1)**: in eval-tower quality, a row the agent or its configuration
  failed (`task_failed`) scores 0 and stays in the denominator; only platform-caused rows
  (`infra_failed`, `scoring_failed`) are excluded. A configuration that fails more MUST score
  lower, never shrink its own denominator. Rows self-identify via
  `quality_denominator_policy: task_failed_scores_zero_v1`; era `E17-eval-task-failed-scores-zero-quality`
  marks the boundary, and pre-E17 quality (which dropped those rows) is not comparable across it.
- **Promotion is decided on the production-optimal configuration alone.** A regression in a
  `BASELINE`-category measurement is NOT a promotion blocker and MUST NOT be cited as one;
  a `BASELINE` improvement is NOT a promotion argument. Baselines are recorded to quantify
  what an already-adopted optimization buys, and appear only in an addendum. A gate that
  blocks on a non-production arm is defective and is repaired, not waived. Where an
  instrument cannot exercise the role's registered production recipe (e.g. `llama-bench`
  cannot drive speculative decoding), its cells are RECORDED and reported alongside and
  MUST NOT by themselves block promotion. Supersedes the protocol-scoped statement at
  `measurement/protocols/bench-cpu.md:216-220`, which is generalised by this clause.
- **Deterministic replay before regeneration** *(operator-ratified 2026-07-27; absorbed into the
  constitution by this v2 — previously lived only in the digest)*: if a result can be obtained
  without inference — by deterministically rescoring or transforming previously saved outputs —
  ALWAYS do that instead of regenerating. Scorer/converter/extractor defects get a tail replay
  over banked outputs; regenerate only when the generation path itself was defective. Quality
  scores transfer across kernel eras once parity is proven; rebaseline only the axis that
  changed. Before any full-suite rerun, prefer focused runs on the discordant items. Pre-commit
  a stopping rule before any bench campaign.
- **Consolidated apply-time ratification** *(operator-ratified 2026-07-27; absorbed likewise)*:
  evidence collection and validation never wait on a human signature. The human signs ONCE, at
  apply time, over a consolidated bundle (protocol + evidence hashes + validation results +
  exact state diff). Human-only writes remain exactly: era-registry rows, this constitution and
  its annexes, AutoPilot baseline-state applies, production freezes/cutovers, host reboots. A
  failed validation re-presents the SAME apply token with updated hashes — never a restarted
  chain. Boundary tokens are presented only while compute is saturated; unrelated work never
  gates on a pending token. Operator-presented commands must be pre-validated end-to-end.
- **Evidence must be DURABLE, not merely hashed** *(operator-ratified 2026-08-02)*: a
  ratification bundle records evidence hashes, but a hash over an artifact that no longer
  exists proves nothing — there is nothing left to check it against. Evidence backing any
  ratified or production-affecting claim MUST therefore live inside a repository, under
  `epyc-inference-research/data/<campaign>/`, with a `SHA256SUMS` and a README stating what
  was measured, when, and which claim it backs. Scratch paths (`/mnt/raid0/llm/tmp/...`) are
  valid for work in progress and MUST NOT appear as the evidence citation of a ratified
  claim. Artifacts too large to carry (multi-GiB imatrix files, build trees) are recorded
  hash-and-provenance-only, and the citation says so explicitly rather than pointing at a
  blob that is not there. Enforced by `scripts/validate/check_evidence_durability.py`, which
  fails on any citation resolving outside the repository or to a missing path.
  *Origin: on 2026-08-02 the master registry was found citing 158 unique scratch paths,
  including the MMMU-250 result that gated a live vision model cutover. 152 still existed and
  4.0 MiB carried nearly all of them — full exposure, no loss yet. The gap was constitutional
  rather than clerical: §5 mandated the hash and was silent on where the artifact must live.*
- **Evidence retention and reclamation** *(operator-ratified 2026-10-25, `RATIFY-WS58-RETENTION-LESSONS-20261025`)*: the
  durability clause above says where evidence must live; this clause says what may not be removed
  while it is still the only copy. It grants no reclamation authority to anyone. It bounds the
  removals that other approvals authorise.
  - **Homes.** Evidence behind a ratified or production-affecting claim lives under
    `epyc-inference-research/data/<campaign>/` with a `SHA256SUMS` and a README. Design, decision
    and review documents live in root `docs/` (`docs/design/`, `docs/reviews/`,
    `docs/coordination/`) or in the owning handoff. Evidence for work in progress or a provisional
    result may stay in scratch until the result is ratified, and is carried to its home then.
    **Reproducible data is never carried**: worktrees, build trees, raw logs and downloads stay in
    scratch, and a claim that cites one records it hash-and-provenance-only.
  - **Durability classes.** This aligns the durability clause above with the operator ruling of
    2026-08-03 that raw campaign data stays on local disk, gitignored. There are three classes:
    - *carried-in-git*: tracked and reachable from a pushed ref;
    - *durable-untracked*: the bytes sit under `epyc-inference-research/data/<campaign>/` on this
      host, gitignored, and are covered by a `SHA256SUMS` that is itself carried in git;
    - *hash-and-provenance-only*: the bytes are not kept; the SHA-256, size, collection recipe and
      provenance are.

    The first two satisfy "inside a repository" above. A durable-untracked artifact has no
    off-host copy.
  - **The reclamation predicate binds every reclaimer**: an interactive session, a wrap-up
    cleanup, a trash sweep, an approved volume reclaim and an autonomous loop alike. A path under
    `/mnt/raid0/llm/tmp`, `/mnt/raid0/llm/worktrees`, `/mnt/raid0/llm/.trash` or
    `/mnt/raid0/llm/state` may be removed only when ALL of these hold:
    1. **Not cited.** No record cites it. The citation sources are: root handoffs (active and
       blocked, on `origin/main` and in the working tree); the compute queue (FILLERS, grants and
       launchers); the canonical belief ledger; the research registry; AutoKernel campaign
       inputs; the scratch manifest; the session bus; the observer registry; and crontab. A cited
       path becomes removable only after it is promoted to its home and every citing record is
       re-pointed (`REPOINTED from`), or after it is de-cited. **No removal may take the sole copy
       of a cited artifact.**
    2. **Not KEEP-marked.**
    3. **No size threshold.** Size is a reported column only. No keep-or-remove verdict reads it.
    4. **Fail-closed.** A citation source that cannot be read makes the verdict UNVERIFIABLE, and
       an unverifiable path is kept.
    5. **Re-checked at every step.** The citation check runs at plan time, again at execute time,
       and again on the original path at purge time.
    6. **Trash first, then held.** Removal moves the path to the trash. A trashed entry is purged
       no sooner than 7 days after trashing. A batch approval does not shorten the hold. Only an
       exact-path, per-entry approval with a clean re-check does.
    7. **Explicit target.** Exact paths only: no glob, pattern, `find -delete` or listing-driven
       sweep.
    8. **Tombstone before unlink.** The purge record is written and fsynced before anything is
       unlinked. It carries the original path, a SHA-256 computed immediately before removal, the
       size, and the approval it acts under.
  - **Three states, not two.** A verifier distinguishes three cases for a cited artifact:
    present and hashing correctly is *conforming*; absent with a tombstone is *expected
    absence*; absent without a tombstone is a *defect*. A defect is reported as an incident,
    never left as a silent gap.
  - **Scope and enforcement.** The autonomous-loop expiry grant drafted on 2026-08-03
    (`artifacts/operator/autokernel-policy-draft/evidence-retention.draft.md` §3.2-§3.7) is not
    enacted by this clause. Until it is, loop reclamation is governed by this predicate like any
    other. The enforcers are the guards named in `agents/shared/OPERATING_CONSTRAINTS.md` →
    *Destructive operations* and `epyc-inference-research/scripts/validate/check_evidence_durability.py`.
  *Origin: the 2026-10-25 reconciliation (`docs/reference/tmp-loss-reconcile-2026-10-25.md`) found
  244 real losses among 497 handoff-cited `/mnt/raid0/llm/tmp` paths. The 2026-10-20 volume reclaim
  skipped its citation check for every entry under 0.02 GiB, which covered 72 of the 73 cited paths
  it removed. A follow-on script then purged that batch out of the trash within two minutes. §6
  already pointed here, but the clause had never been written.*
- **Validators**: `scripts/validate/check_claims_grammar.sh` (warn-mode; scans new handoff/index
  diffs for uncited decision-flavored numbers — built 2026-07-30 per ledger L5); journal rows
  carry `protocol_id`; the ATTESTATION artifact (findings-04 §B) is the `attest <id>` referent.
- **Measurement-debt queue**: when a number is demoted-to-prior, a re-measure ticket is created
  at `handoffs/active/measurement-debt/` keyed by corpus type; the master handoff index surfaces
  outstanding items. Closing a debt item requires a new measurement citing the current protocol.

## 6. Retroactivity & reconciliation

**Scope first**: the claim grammar governs **decision-gating claims** only. It does NOT govern
training data (episodic memories, item-difficulty priors) or narrative history (progress logs,
archived handoffs). Mislabeling those as "claims to be purged" is the inverse category error.

**Prime directive**: *never destroy primary records; demote, label, or re-derive
interpretations.* Three verbs:

- **retro-certify** — provably produced by a now-named protocol (command/env/reps recorded) →
  `protocol_id: <P> (retro)`, full claim status, no re-measurement.
- **demote-to-prior** — real data from an unknown/flawed instrument → hypothesis formation and
  item-difficulty priors only; CANNOT gate; a decision resting only on demoted numbers gets a
  re-measure ticket (priority = consumer impact).
- **retire-view** — derived artifacts (frontiers, baselines, dashboards) rebuilt under current
  policy/era; the old view archived read-only, never edited in place.

Known-contaminated data keeps its supersession tag (`bug_corrupted_by`) — tagged history, not
deletion.

### 6a. Instrument-era registry

The authoritative era table is `epyc-orchestrator/orchestration/instrument_eras.yaml`
(append-only, human-written, consumed by every replay/dashboard/verdict tool). This file no
longer duplicates it — the v1 copy had silently gone stale (missing E6/E7/E8). Era-class rules
that ARE constitutional:

- Each era row names its boundary, scope, and reconciliation verb; within-era comparisons only.
- **`scope: autopilot_tooling`**: when an orchestrator code fix retroactively invalidates
  historical measurements for specific suites, append an era with this scope. Reconciliation =
  targeted re-measurement of affected suites only, never wholesale demotion: affected journal
  rows keep values but get `bug_corrupted_by`; the planner ignores them for those suites only.
  (Example: 2026-07-11 toolrunner backend fix → only `tool_use` scores on broken-backend trials
  invalidated, not full trial quality.)
- ⚠️ Era-keying false friend: `speed_metric_mode` is identical on both sides of the E2 speed fix
  — key on `pareto_epoch_ts`, never on it.

### 6b. Per-corpus reconciliation rulings (2026-06 reconciliation, still governing)

| Corpus | Items | Verb | Notes |
|---|---|---|---|
| Bench results (`data/cpu_optimization/`) | 65 dated dirs | 48/56 post-04-26 retro-certify (command lines + env as witness); 8 doc-less + 9 pre-canonical + ~30 March-era → demote | Pre-canonical protocol empirically collapsed on re-measurement |
| Autopilot journal (current + rotated) | ~1200 rows | Immutable facts; never rescaled in place; era keys per 6a | |
| Pareto archive / baselines | 250 entries + 148 HV points | Entries retro-certify with era stamps; `hv_history_by_tier` (no timestamps, inflated speed) → retire-view | Frontier/baselines restart fresh at E4 |
| Episodic/routing memory | 287,682 rows | Demote wholesale; out of claim scope (training data) | No reward decomposition stored → selective correction impossible |
| Model registries (lean 12, research ~37) | 49 entries | Canonical-era retro-certify; sweep-era 2026-03-21 + 2026-01 → demote + re-measure queue | ⚠️ Free-text date/protocol YAML comments are the only witness — reformats must not destroy them |
| Handoff/index claims | 732 claims / 71 files | History stays as written; grammar rule applies to new diffs only; 5+ index files → retire-view | Ported rows cite protocol or carry `claim:unverified` |
| Per-question eval corpora | 3187 + 1818 rows | Both demote as item-difficulty priors feeding core_v2 | 3way set era-labeled externally by date (no scoring_method fields) |
| Strategy store / STM / planner narrative | 1424+ entries | Findings-01 Phase 4 (provenance or regeneration) | Narrative citing a demoted number fails provenance |
| Agent memory | 49/108 files carry numbers | Pointers, not claims; sessions re-verify per memory-recall caveat | |
| Kernel-research strategy store (`scripts/kernel_rnd/kernel_store.py` SQLite; rows written before 2026-08-03) | pre-ratification rows | demote-to-prior (:180-182) + quarantine | Narrows the `Strategy store / STM / planner narrative` ruling above for these rows only — their evaluator never gated on coherence, so correctness labels were emitted without an anchor comparison and are not verdicts. Quarantined from every correct-only frontier and readiness computation; a lineage decision resting only on them gets a re-measure ticket (:164-166). Rows of that corpus written by the routing planner or the STM are NOT affected. |

**Known limits (accepted)**: (a) historical journal rows lack per-question IDs — old T1 quality
is era-comparable only within (n, era); the per-question ledger starts clean at E4. (b) episodic
Q-values cannot be selectively corrected — wholesale demotion is the only honest verb.

**Explicit dump list (the only true deletions)** — everything else, including supersession-tagged
rows and dated backups, is kept: `autopilot_journal.{jsonl,tsv}.run3-poisoned` (104 rows) +
`archived_backups/autopilot_journal.jsonl.broken-run-backup` (6 rows); the 2026-04-29 *morning*
multi-arch "Probe A" first pass (its own re-run's decision.md: "almost entirely contamination");
the two corrupted `thinking_deepseek_*_baseline` runs in `REBENCHMARK_NEEDED.md`. Disk-hygiene
candidates (~1.2GB superseded embedding blobs under `repl_memory/sessions/`) are an operator
call, not contamination. Autonomous-loop reclamation of the enumerated expirable
classes is governed by §5 *"Evidence retention and reclamation"*; this list is otherwise closed and
confers no authority beyond its own enumeration.

## 7. Quick-reference: what to do when you encounter a number

1. **Era-label it** — `instrument_eras.yaml` (timestamp, scope, boundary).
2. **Apply the verb** — retro-certified → use as claim; demoted-to-prior → hypothesis only, open
   a re-measure ticket if it must gate; retired-view → consult the rebuilt view.
3. **Never edit historical records to "fix" them** — append.
4. **New measurements** — cite a protocol from §2. No protocol → observation, not claim.

## CHANGELOG

- **2026-12-07 (v2.x)** — AMENDMENT (RC-6a, new protocol `P-REV-1`, operator-ratified): reviewer calibration accounting (§1, §2, §3, §4, appendix), with Cohen's κ, a declared abstention estimand and its reported rate.

- **2026-11-26 (v2.x)** — AMENDMENT (Annex Q, new protocol `P-MEMEVAL-1`): admits Tulving 200ch/100K and BEAM 128K
  as the M-12 memory-on vs memory-off instruments (operator decision OP-42, 2026-11-26). Fixes prompt-matched arms,
  reader pinned by recipe hash, no truncation rule, the Tulving headline with bin 0 included, the BEAM headline with
  abstention excluded, the judge rules of 2026-11-09 (judge != reader, fixed across arms, self-judging banned), and
  the `admit_beam_runs.py` / eight-item checklist admission gate. Grants no compute window and sets no routing,
  promotion or threshold. Eval-pool registration stays a separate decision.

- **2026-11-24 (v2.x)** — AMENDMENT (Annex Q, `P-AB-1` and `P-PAIRED`): every quality-eval comparison
  whose claimed effect is a scaffold, harness, prompt, routing, feature or reviewer-arm effect gains a
  **same-configuration rerun arm** (the baseline arm executed a second time, identical configuration and
  seed policy, fresh run, same tasks). The rerun **flip rate** (tasks whose binary correctness differs
  between the baseline and its rerun, with directional counts and a 95% Wilson interval) is reported
  beside the effect, and an effect no larger than the flip rate (`|Δ| ≤ flip_rate`) is NOT claimed. A
  comparison without a rerun arm is an observation. Adds a requirement only: prospective, no earlier
  verdict, baseline or number is edited or relabelled, no threshold is derived from the source's 13%
  median. Extends the `P-PAIRED` verdict grammar by an appended `rerun-flip` field and `rerun` ref.
  Decision AEI-RERUN-ARM-OD, operator option (a), 2026-11-24; provenance `intake-2934#record`.

- **2026-11-24 (v2.x)** — AMENDMENT (Annex Q, `P-PAIRED` and `P-CAL`): SUPERSEDES the E7c `P-PAIRED`
  era anchor and the sentence that called E7c P-PAIRED verdicts "NOT affected" by the scorer. The anchor
  (worker_general vs worker_math, b=61, c=58, p≈0.855, "indistinguishable") used v1 `math_verify` labels,
  which ignored `<answer>` tags; replayed through scorer semantics `strict_finals_v2_20261124` with no
  inference (same 1,583 rows, `paired_stats.mcnemar_verdict`) it is b=12, c=2, exact p=0.0129, "a_better".
  The E7c math `P-CAL` ECE/AUROC and the length-confounding reading are re-scored under v2 and recorded as
  an observation, never a baseline. No earlier number is deleted; v1 stays as history. Evidence:
  `orchestration/reports/eval_tower_math_rebaseline_E7c_replay_scorer_v2/replay.jsonl`.

- **2026-11-22 (v2.x)** — AMENDMENT: **Annex V** (`measurement/protocols/divergence.md`) created as a
  **seventh** annex holding `P-KLD-1`, the protocol for any KL-divergence, perplexity or top-1
  agreement number used to compare two artifacts, kernels, routes or configurations of one model.
  Supersedes the layout sentence (`six` → `seven`) and the annex key line; §2 gains one row. Load-bearing
  content: full-vocabulary only, with `llama-perplexity --kl-divergence` declared a lossy, truncated
  instrument (`uint16` base window of 16 nats, reference entries below −16 nats dropped); FP64 summary
  sums; a declared estimand before capture; a source-document-cluster bootstrap, never the tool's
  per-token `±` or a σ multiple built from it; no model-independent bands; a fail-closed runner and a
  durable receipt; and, on a MoE, no attribution to the codec without a route-pinned `R×Q` cell.
  Defines how PPL, top-1 agreement, coherence and speculative `α` relate to KLD (none substitutes for
  it) and demotes earlier divergence numbers to prior unless their receipts prove every field. §V11
  leaves Annex K `P-AK-SEARCH-1-A5` (graph-fusion KLD keep gate) operative as a search verdict.
  Distilled from `local-inference-lab/rtx6kpro@44e817b` `kld/README.md` (research intake
  2026-09-07, item 4.5; autokernel-rebuild R23-47; operator queue OP-38).

- **2026-11-19 (v2.x)** — AMENDMENT (Annex K, new protocol `P-SERVE-1`): the kernel-champion serving
  A/B instrument. It records the recipe a run must pin (recipe hash, launch argv, resolved-recipe build
  digests, paired ABBA order, `np`, frozen prompt set), the per-launch residency proof (R23-60), the
  floor (`unit = process`, matched floor `n` in 24–256 with an interval), headline admissibility (at
  least 14 independent launches per arm) and the gate rule (a unit mismatch refuses; `PROMOTE` needs a
  decisive, positive effect). It describes what `loop/serving.py`, `serving_gate.py`, `floor_units.py`,
  `headline_admissibility.py` and `accumulate.py` already enforce, lists the enforcement gaps, and changes
  no threshold, gate or code. Distinct from `P-SERVE-SEL-1` (Annex Q). Closes RATIFY-MEAS-2.

- **2026-10-25 (v2.x)** — AMENDMENT (§5, `RATIFY-WS58-RETENTION-LESSONS-20261025`): adds *Evidence retention and reclamation*,
  the clause §6 already pointed to. It names the evidence homes, and reproducible data is never
  carried. It aligns the durability clause with the 2026-08-03 durable-untracked ruling (three
  durability classes). It binds every reclaimer to one predicate: not cited (enumerated sources),
  not KEEP-marked, no size threshold, fail-closed, re-checked at plan, execute and purge time,
  trash-first with a 7-day hold, exact paths only, tombstone before unlink. It adds a three-state
  verifier. It grants no reclamation authority, and does not enact the 2026-08-03 draft's
  autonomous-loop expiry grant. Origin: 244 real tmp losses reconciled 2026-10-25. Operator
  decision D2/D7, 2026-10-25.
- **2026-11-08 (v2.x)** — AMENDMENT (Annex Q, new protocol `P-DOCPARSE-1`): document-parser comparison on the
  200-PDF OpenDataLoader corpus, with a decision rule committed before the ODL-013 r2 run. Ratified by the operator
  through a decision prompt (remote app). Draft sha256 7be1598473648fb6cfcb2b81b4cf7e5ebfeb8983fe6627b70f254a4bd2b1a6b9.
  Scope: born-digital documents of this corpus; no routing, promotion or deployment effect.

- **2026-09-27 (v2.x)** — AMENDMENT (Annex K, `P-AK-SEARCH-1-A4`): the AutoKernel controller may
  adopt a runtime configuration of its own full selected serving launch (one declared field:
  threads, CPU list, NUMA policy, or a policy-listed env key such as OpenMP placement or a
  load-thread cap) as its experimental execution recipe, at keep-grade evidence. Arms are declared in
  advance and bit-exact only. An arm must clear the current recipe's matched serving floor in the
  same order-randomized paired serving A/B a source keep uses, and the correctness gates are
  unchanged. Adoption is a measurement-epoch boundary. The runtime surface enters the declared host
  state, and the serving floor recomputes under the adopted recipe. It is not search-grade: no
  banking, composition, readiness or durable statement. The strict search-grade path remains
  available, and it is the only one that can admit a non-bit-exact arm, via the evaluator's existing
  coherence gate. No production, registry or lineup effect; every denial stands. Operator directive
  2026-09-27; first consumer DS41-C57 (OpenMP placement).

- **2026-09-26 (v2.x)** — AMENDMENT (Annex Q, new protocol `P-SERVE-SEL-1`): text-LLM
  serving-selection load-sweep A/B. It covers selection-policy arms on a single-instance tier that
  saturates under load, TTFT-bound, orchestrator in the loop, `instrument_class=serving`. Primary
  metric: TTFT-SLO attainment per block. The floor comes from 24 A/A block pairs at unit = arm. A
  candidate must beat its comparator by more than the floor at ≥2 saturating load points in W1 and
  reproduce at ρ=1.25 in a holdout window W2 ≥24 h later. Quality must be non-inferior. PAIRED-CI-1
  applies within a window only, and W1/W2 are never pooled. A null is a BOUNDED-NULL-1 statement.
  Specialises P-AB-1 for load. First consumer: decision-aware-routing.md DAR-LAT-3. Operator
  decision OP-62, ratified 2026-09-26 (orchestrator-design session).

- **2026-09-26 (v2.x)** — CLARIFICATION (Annex K, `P-AK-SEARCH-1-A3.1`): the epoch in A3 Clause 1 is
  the **measurement epoch**: anchor commit, build recipe and declared host state, EXCLUDING actor
  configuration (planner/author/critic models, efforts, thinking, limits, prompt knobs, and the
  manifest's actor roster). Planner-history comparability and the do-not-repeat gate key on it, so an
  actor change no longer hides same-anchor results or re-admits already-measured mechanisms. Legacy
  records with no measurement identity fail closed to the full epoch. The full epoch stays the
  provenance key. A3's text never named actor configuration, but the implementation had folded it into
  host state through `enrolled_manifest_digest`; both readings are recorded in the annex. Implementation:
  epyc-inference-research `d643d794` (`ResolvedCampaign.measurement_digest`). Operator decision OP-60,
  2026-09-26.

- **2026-09-23 (v2.x)** — AMENDMENT (NIB2-59): §5's trust boundary now names the agent digest
  `agents/shared/MEASUREMENT_POLICY.md` explicitly. The digest already declared itself human-amendment-
  only (its *Trust boundary* section) and every past edit to it was a ratified commit, but §5's list
  omitted it, so nobody could tell whether an agent could edit it. Resolves that contradiction in the
  direction practice already followed. No rule changes. Operator ruling 2026-09-23.

- **2026-09-23 (v2.x)** — AMENDMENT (ETR-1): eval-tower quality counts agent/config-caused failures
  (`task_failed`) as 0 inside the denominator; platform failures stay excluded. Previously both were
  dropped, so a crashing configuration was not penalized. Opens era
  `E17-eval-task-failed-scores-zero-quality` (scope `eval_quality`) in `instrument_eras.yaml`; this
  fences pre-boundary quality evidence as priors. Implementation: epyc-orchestrator `44d0d4a0` +
  `927380a5`. Operator ruling 2026-09-23.

- **2026-09-16 (v2.x)** — AMENDMENT (Annex Q, `P-CAL`): all four calibration baselines are marked
  **CONTAMINATED by speculative decoding**, and P-CAL's decision uses are **SUSPENDED** pending EV-CONF-2
  (a spec-off GPU probe). llama.cpp v7/v9 reports `prob=1.0` with an empty top-k for draft-accepted
  tokens, so the completion-probability geomean on `draft-mtp` servers averages placeholders. E7c math
  is saturated and INVALID; EV-4c code is contaminated by an unmeasured amount and is demoted-to-prior.
  RLVR code-reward calibration and EV-5/EV-7 verifier promotion may not gate on P-CAL until the
  suspension is lifted. Standing re-baseline rule: confidence metrics are admissible only from spec-off
  runs or with placeholder tokens excluded. Supersedes the "geomean length confounding" attribution
  of math AUROC as its primary explanation, and the §2 P-CAL status cell; no historical number is
  deleted or edited. Evidence: epyc-orchestrator `b98dee18` and `f2e9ee07`. Operator decision
  2026-09-16, option (a).

- **2026-09-08 (v2.x)** — AMENDMENT: three appendix blocks ratified as ONE decision out of the
  2026-09-08 champion / R23-58 / INF-70 campaign — **INSTRUMENT-CLASS-1** (a bench-surface number is
  never a serving number), **FLOOR-UNIT-1** (a floor carries its unit; n=10 on a tail statistic cannot
  gate), **BOUNDED-NULL-1** (a null states its power and proves its knob fired). §3 gains two required
  declarations (`instrument_class`, and the two fields a null must carry); §4 gains three measured rows
  and the rule that a floor row without a `unit` is not a gate input. INSTRUMENT-CLASS-1 **extends**
  the §5 promotion clause — which already held that an instrument unable to run the production recipe
  MUST NOT block promotion — with its converse: such a cell MUST NOT headline either. No existing
  ratified block is superseded, and no threshold or gate behaviour changes.

- **2026-08-23 (v2.x)** — AMENDMENT: **Annex D**
  (`measurement/protocols/determinism-parity.md`) created as a **sixth** annex, filed by instrument
  class, holding `P-PARITY-1` (greedy-output parity between two decode configurations) and
  `P-NONDET-1` (run-to-run non-determinism detector). These are the first protocols of any kind for
  output identity; every parity check in the repo until now was ad hoc. Supersedes the layout
  sentence (`five` → `six`) and the annex key line; §2 gains two rows, both staged. Load-bearing
  content: n >= 5 prompts (a 1-prompt check false-clears at a measured rate near 50%), fresh process
  per phase (1/5 vs 4/5 measured, despite `cache_prompt=false`), per-prompt reporting with the
  first-differing-generation-token index and **never** an aggregate, an f16-KV confound control, and
  `GGML_CUDA_LOG_MMVQ_ROUTE=1` route capture because EPYC-local `a6b4b5263` is explicitly
  "numerically-valid (not bit-exact)" at `ne11 >= 2`. Filed by research-intake wave-2 plan row H22.

- **2026-08-03 (v2.x)** — AMENDMENT: **Annex S** (`measurement/protocols/speech.md`) created
  as a **fifth** annex, filed by modality, holding the STT (`P-STT-1`, `P-STT-2`, `P-STT-3`,
  `P-STT-REL-1`) and TTS (`P-TTS-1`, `P-TTS-2`, `P-TTS-3`, `P-TTS-REL-1`) protocol families —
  the first measurement protocols of any kind for the `whisper_stt` and `qwentts_tts`
  backends. Supersedes the layout sentence (`four` → `five`) and the annex key line; §2 gains
  eight rows. `P-AK-SEARCH-1`'s owning-annex set is extended to "B, Q, G or S".

- **2026-08-02 (v2.x)** — §5 gains **evidence durability**: evidence for a ratified claim must
  live in-repo under `epyc-inference-research/data/<campaign>/` with hashes and a README;
  scratch paths may not be the citation of record. Closes a gap where the constitution
  required evidence hashes but never required the evidence to survive. Enforced by
  `scripts/validate/check_evidence_durability.py`.


- 2026-07-30 — v2 restructure RATIFIED (operator apply 20260730T103218Z): core + `measurement/protocols/` annex split; metric-scoping section
  added; stale era-table copy replaced by registry pointer; P-GPU-1 placeholder/ratified blocks
  merged. Full delta: `artifacts/operator/measurement-v2-draft/RATIFICATION_LEDGER.md`.
- 2026-07-31 — AMENDMENT: measurement categories `OPTIMUM`/`BASELINE`/`CANDIDATE` added to §3
  claim grammar; promotion-on-production-optimal clause added to §5 Governance, superseding the
  protocol-scoped rule at `measurement/protocols/bench-cpu.md:216-220`; `bench-cpu.md:91-92`
  narrowed so non-production-recipe cells record but do not block. Origin: repeated wasted
  measurement runs from conflating a spec-off BASELINE with a no-draft-path OPTIMUM.

## MI210-SUBSTRATE-CONSTANTS-1 — measured substrate constants (RATIFIED 2026-08-03)

Every roofline denominator this project uses is measured, not assumed. Each traces to a
committed receipt under `epyc-inference-research/data/`.

| Constant | Measured `[M]` | Derived `[D]` | Receipt |
|---|---|---|---|
| Peak fp16/bf16 matrix | **172.2 TFLOPS** | 181.0 | `data/mi210-mfma-peak/20260803T143200Z/` |
| Achievable HBM bandwidth | **1433.3 GB/s** | 1638 (datasheet) | `data/mi210-achievable-bandwidth/20260803T124401Z/` |
| PCIe H2D / D2H | **28.89 / 28.20 GB/s** | 31.5 (Gen4 x16) | `data/mi210-h2d-d2h/20260803T131500Z/` |
| Ridge, measured basis | **120.1 FLOP/byte** | — | derived from the two above |
| Ridge, spec basis | — | 110.5 FLOP/byte | retained for cross-vendor comparison |

`B*` on the measured basis: Q4_K 34 · Q8_0 64 · bf16 120.

**Usage rule (binding).** Use the **measured** basis for headroom and campaign sizing; use the
**spec** basis for cross-vendor comparison; **never mix them, and always state which was used.**
A utilisation quoted without its denominator is not a number. Two failure modes this rule exists
to prevent, both observed in 2026-08: converting our own figures to a measured basis while a
competitor's remain on spec, which makes a gap look smaller without it being smaller; and
dividing a per-OAM FLOPS figure by a per-GCD bandwidth, which is how a vendor knowledge base
published a ridge point off by 2×.

**Grade.** These are substrate constants at OBSERVATION grade. They describe the machine, not a
candidate: they license no promotion, no era row, and no release claim.

## AGGREGATION-SPEEDUP-1 — speedup aggregation (RATIFIED 2026-08-03)

**Rule.** Aggregate per-item speedups as `harmonic_mean({s_i : i correct})`, reported **beside**
`correctness_rate`, never instead of it.

**Forbidden:** a harmonic mean over any set containing failure-clamped sentinel values. Failures are
counted in `correctness_rate`; they are never encoded as a speedup and folded into the aggregate. A
published headline in this literature moved **2.8× on byte-identical outcomes** purely from the choice
of clamp constant — a single number whose value is set by a convention rather than by the data.

**Why harmonic and not geometric.** Harmonic mean punishes slowdowns heavily and nearly ignores large
speedups, which is the asymmetry we want: large wins on minor items should not offset a regression.
Geometric mean is the documented attack surface — `[0.1, 1000]` across two items yields a geometric
mean of 10 while one item regresses, and agents have been shown to perform exactly that optimization.

**SCOPE — this governs speedup and ratio aggregation ONLY.** It does **not** reach the
completion-probability geometric mean used for confidence calibration in the autopilot RLVR path, which
is a different quantity with a different justification. An audit on 2026-08-03 found **zero** sites
applying a geometric mean to speedups, so this rule is **prospective**: it prevents a future choice
rather than correcting a present one. Do not let a future sweep "retire geomean" by grepping the token.


## PAIRED-CI-1 — paired confidence intervals (RATIFIED 2026-08-03)

**Rule.** Paired comparisons report a closed-form paired confidence interval, computed **with the
small-K correction**.

**The small-K correction is mandatory, not advisory.** Without it, relative error is roughly **70% even
at N=2000**, because a `1/(K−1)` per-question bias does not average away as N grows. At the K=3–5 reps
this project typically runs, omitting it makes the interval worthless — worse than reporting none,
because it looks like rigour.

**Do not add bootstrapping.** The empirical-variance z statistic, the bootstrap and the sign test are
proven equivalent for this estimator; resampling machinery would add cost and no information.

**What this closes.** Before this rule, paired comparisons reported point estimates with no interval.
`llm_primitives/stat_tests.py` provides `wilson_interval` (a binomial proportion CI) and **no paired
CI** — so this is a genuine gap, not a restatement.

**SCOPE LIMIT, binding.** The estimator models two noise sources: data and prediction. **This
project’s dominant hazard is a third — environment/machine drift — which pairing does NOT remove**
unless both arms are interleaved within one environment window. The affine drift correction that
handles that third source **is not implemented anywhere in this project as of 2026-08-03**. Therefore:
a paired CI computed under this rule is valid for arms interleaved in one window, and **may not be used
to rank close variants across windows** until the drift correction exists. Adopting this alone is half
the instrument, and the half that is missing is the one that bites hardest here.


## CENSORING-1 — right-censoring and robust aggregation of repeats (RATIFIED 2026-08-03)

**Rule 1 — right-censoring.** For any benchmark with a wall-clock cap, a run that reaches the cap
scores **0**. The censored magnitude is **never imputed, extrapolated, or replaced by the cap value**.
The principle generalises: *make the score’s dependence on the measurement vanish at exactly the point
the measurement stops being informative.*

**Rule 2 — robust aggregation of repeats.** Aggregate R repeated timings with the **Hodges–Lehmann**
estimator (median of pairwise means) rather than the arithmetic mean. Drop-in, no other implication.

**Explicitly NOT adopted: `eff@k` as a scoring function.** It saturates — a caveat derivable from its
own defining equation and not stated in its source: on the hardest level the ceiling is
`α/(α−1) = 2` at `α = 2`, so **a 2× and a 1000× score identically**. It is unusable wherever magnitude
matters, which for kernel and serving work it does.

**BLOCKING PRECONDITION on any harness adopted to implement Rule 1.** The reference implementation in
the literature executes untrusted generated code in bare subprocesses with a documented inability to
kill `try`/`except` infinite loops. On a host shared with live inference servers that is not runnable
as delivered. **Adopt the rule; run it under our own isolation.**


## CONFORMANCE-VECTORS-1 — cross-backend numerical conformance vectors (RATIFIED 2026-08-03)

**Decision.** Cross-backend numerical conformance vectors are adopted as a **first-class instrument**.
Instruments touch the measurement trust boundary, which is why this is a ratified decision rather than
a task.

**What the instrument is.** Committed, edge-weighted test vectors that pin a decoder **bit-exactly**
rather than to a tolerance: each case carries the decoded value **and** its exact bit pattern, weighted
to boundaries and to the step either side of them.

**Two design requirements, both load-bearing.**

1. **Dual contracts per format.** Where a spec behaviour and our implementation behaviour legitimately
   differ, they are recorded as **two separate contracts**, so a backend cannot satisfy one by breaking
   the other. This is what lets a compatibility path be recorded as *documented-divergent* rather than
   as a bug.
2. **VERIFIED vs ASSERTED, per row.** Every row names the test that consumes it, or is marked
   `not yet checked`. A backend is conformant only if a test actually consumes the vectors; anything
   else is an observation from reading source and is marked as such.

**What motivated it.** An audit on 2026-08-03 found **three different answers for the same
quantization edge case across seven backend sites** in our own tree — CPU finite, HIP/Metal/SYCL/Vulkan
/OpenCL +Inf, CUDA ≥12.8 NaN. Nothing had compared them **because nothing ran**.

**Known limitation, recorded at adoption.** Hand-written vectors drift — that is the same failure mode
they exist to document. The `VERIFIED`/`ASSERTED` column is what makes the drift visible rather than
silent.


## INSTRUMENT-CLASS-1 — a bench-surface number is never a serving number (RATIFIED 2026-09-08)

**Rule.** Every measurement declares exactly one `instrument_class`:

- **`serving`** — the instrument runs the role's registered production recipe: its drafter, its
  batching, its concurrency, its pinning. **Absolute numbers come from this class and no other** —
  headlines, rates, operating-point choices, capacity claims.
- **`bench`** — a kernel A/B surface (`llama-bench` and its kin). Admissible for build-vs-build
  comparison **on its own surface**, where the absent production machinery cancels between arms.
  **Inadmissible as an absolute headline, as a rate, and in any cross-surface ratio.**

**A comparison whose two sides carry different classes is REFUSED, not caveated.** No footnote
repairs it: the two surfaces are not measuring the same system.

**What it cost, measured 2026-09-08** — champion `ef81196d5`, Qwen3.8-27B-Q8_0, MI210. Asked for the
model's decode rate, this project answered with `llama-bench` `tg128`: **31.0 tok/s**. The
production-recipe answer, same build, same day, is **79.25 tok/s** — a **2.5× understatement of our
own system, stated confidently.** The cause is structural rather than a tuning gap: **`llama-bench`
cannot do speculative decoding at all**, so on a served path with a drafter in it `tg128` was never
measuring the served configuration. Receipts:
`epyc-inference-research/data/ak-champion-maxperf-2026-09-08/` (research main `7020bb94`); design
record `docs/design/champion-max-performance-20260908.md`.

**The A/B is not retracted; its promotion to a rate is.** That same pair (production 29.4 / champion
31.0, **+5.63%**) remains a valid kernel-vs-kernel comparison inside the `bench` class.

**The class gap is not a constant, so it cannot be corrected away.** On the same day the serving gate
fired for the first time, over the same six keeps: the `tg128` proxy read **+5.958%** while the
serving instrument returned *"cannot tell, probably slightly negative"* — **−2.18% at n=10, not
decisive**. An **11-point** proxy-vs-truth gap that disagrees in **sign** as well as magnitude. A
calibration factor between the classes would have to be fitted per keep, which is to say there is
none. Receipt: `epyc-inference-research/data/ak-r2358-shim-serving-2026-09-08/`
(research main `7020bb94`).

**Relation to §5.** §5 already rules that where an instrument cannot exercise the registered
production recipe its cells are RECORDED and MUST NOT by themselves block promotion. This block
supplies the converse and completes that clause: such cells MUST NOT headline either. §5 is
**extended, not superseded** — a bench cell still records, still reports alongside, and still cannot
gate.


## FLOOR-UNIT-1 — a floor carries its unit, and n=10 on a tail statistic cannot gate (RATIFIED 2026-09-08)

**Rule 1 — `unit` is a required field.** Every floor record writes `unit ∈ {arm, session, process}`
alongside harness, n, contention model and host state. **A floor with no unit is inadmissible as a
gate input.** A gate asked to compare an effect against a floor of a different unit **REFUSES** — it
does not warn, and it does not caveat.

**Rule 2 — a floor intended to gate is calibrated at n ≥ 24, and records `n` and an interval, not a
point.** `p95` is an extreme order statistic; at n=10 its own sampling distribution is wide enough
that the point estimate carries no useful precision, and every gate built on it inherits that.

**Why the unit is worth three orders of magnitude.** Measured on one host in one day (INF-70,
2026-09-08):

| scope of variation | sd | consequence |
|---|---|---|
| within-session (**arm**-scoped knob) | **0.501%** | — |
| between-session (**process launch**-scoped knob) | **2.793%** | floor ~**13× coarser** |

A process-scoped knob faces a floor ~13× coarser than an arm-scoped one. Substituting the arm floor
for the launch floor sized a transparent-hugepage A/B at **4 sessions per side**; the correct
session-unit answer is **4,780** — a **1200-fold** error, and one that would have been spent as real
host hours before the design failed to converge. Receipt:
`epyc-inference-research/data/inf70-retest1-2026-09-08/` (research `1780fa7b`).

**Why n=10 is not a tight condition.** The standing serving floor for
`qwen3.8-27b-q8-gpu-dflash2-np4` is recorded as **4.581% at n=10** (it recomputes to **4.494%** from
its own inputs — a second, smaller reason that record is not load-bearing). The same configuration
over **n=24** measures **6.596%**, **1.47× wider**. Bootstrap, 20,000 draws of n=10 from those 24:
median **6.258%**, 5th–95th percentile **4.200%–7.821%**, and only **9.0%** of draws land at or below
the standing value. Receipt: `epyc-inference-research/data/ak-r2358-shim-serving-2026-09-08/`
(research main `7020bb94`).

**Scope limit, binding.** Two conditions differ between those two calibrations (build and window), so
**the 1.47× is NOT a measured degradation of the host** and must never be reported as one. What is
established is the instability of the *estimator*, which is a property of n=10 and holds whichever of
the two conditions moved.

**Grade.** This block adds two required fields and a calibration size. It changes no threshold and
re-verdicts nothing already decided: floors already in force are re-derived under it as measurement
debt, not invalidated retroactively.


## BOUNDED-NULL-1 — a null needs its power and its fired-knob control (RATIFIED 2026-09-08)

**Rule.** *"No effect"* unqualified is not a permitted claim. A negative result states **both**:

1. **Its power** — which effect sizes the design excludes, and at what n. The admissible sentence has
   the shape *"a large effect is excluded; a small one is not."*
2. **A positive control proving the mechanism reached the system under test**, asserted in **BOTH
   directions** — the control must fire where it should and *not* fire where it should not, so that a
   mislabelled arm cannot pass the check.

**A result missing either is recorded as `untested`. It is not a negative result.**

**The worked case (R23-58, 2026-09-08).** 48 launches, 24 per arm, none discarded; both claims
returned null (dispersion ratio OFF/ON **0.713**, p = 0.3159; sd(log) ratio 0.918, p = 0.5854). It is
a *finding* rather than an absence because of two things the design carried:

- **Bound.** At n=24/arm the primary permutation test had **~0.97 power against a 3× dispersion ratio
  and ~0.69 against 2×**. Unqualified "no effect" was forbidden in writing by the pre-registration,
  frozen before the first launch.
- **Control.** All **48** positive-control readbacks fired in both directions: the kernel
  `THP_enabled` flag read back correct **every time**, with AnonHugePages at **~53% of RSS** in the
  control arm and **0.0%** in the treatment arm on every one of 24 launches. **The mechanism
  demonstrably ran and produced nothing.**

Receipt: `epyc-inference-research/data/ak-r2358-shim-serving-2026-09-08/` (research main `7020bb94`) —
pre-registration, `FROZEN-AT-LAUNCH.sha256`, `launches.jsonl`, `thp_proof.txt`.

**The counterexample is from the same campaign.** INF-70's SYNC-18 was untestable as built: its knob
only reached a function that no longer gates execution, so *"no effect"* and *"the knob never fired"*
were indistinguishable in its result table — and they are indistinguishable in **every** result table.
Only the control separates them. Receipt:
`epyc-inference-research/data/inf70-retest1-2026-09-08/` (research `1780fa7b`).

**Choose the statistic from the hypothesis' shape.** R23-58 ran as two interleaved, order-balanced
A/A calibrations rather than a paired A/B, because the available comparator varies the *build* (so a
same-build environment arm is inexpressible) and its median-contrast statistic is exactly what misses
a compressed downside tail — the shape the effect under test would have had. A means-only comparator
can return a null on a real effect, and such a null satisfies neither clause above.


## P-REV-1 — reviewer decision calibration (instrument card; ratified 2026-12-07)

**Gating precondition.** Until the operator merges this block and marks `P-REV-1` ratified in §2,
every reviewer FA / FR / yield / CR / agreement number is an **observation** and MUST NOT gate any
keep / revert / deploy / promote decision. Earlier numbers stay observations after ratification.

**Instrument** = decision corpus id + content hash; gold-label source + version (gate-worthy rows
need at least 2 oracles or human arbitration); reviewer model + quant + grammar flag; grading model;
rubric version; shadow/live mode; n decisions. Changing any field is a new instrument version
(era row, `scope: reviewer_plane`); prior rates are never rescaled. An externally graded sample
also pins `judge=<model-id>@YYYY-MM-DD`.

**Verdict classes.** Accept = `approve`. Reject = `reject`, `reject_to_empty`, `request_changes`.
Accept and reject are *terminal*. Everything else is an *abstention*: `request_evidence`,
`escalate`, tie, parse failure or empty output.

| Metric | Numerator / denominator |
|---|---|
| FA (↓) | accepts on gold-bad / terminal verdicts on gold-bad |
| FR (↓) | rejects on gold-good / terminal verdicts on gold-good |
| Request-evidence yield (↑) | gold-bad `request_evidence` rows / gold-labelled `request_evidence` rows |
| CR (↑) | candidates whose terminal verdicts all agree / candidates with at least 2 terminal runs |

Every rate carries its counts. An empty denominator is reported as not computable, with the cause,
never omitted and never 0. FA and FR are reported separately, with the FA/FR ratio. CR is read
beside accuracy.

**Agreement and abstention.** Report Cohen's κ between reviewer verdict and gold, with the 2×2
confusion matrix, gold prevalence and the reviewer's accept rate (κ falls under skewed marginals).
**Declared estimand:** κ is conditional on a terminal verdict. The **abstention rate** = abstentions
/ all gold-labelled attempted decisions MUST be reported beside κ, broken down by cause, even when
zero. A κ without it is not a claim. Recoding abstentions or treating them as a third class is a
different estimand and is labelled as such. Infrastructure failures (outage, timeout) are not
attempted decisions; their rate is reported separately.

**Homogeneous representation guard.** One reported rate covers one candidate representation (source
benchmark, suite and scoring method, e.g. patch diff, exact answer or code prefix). A mixed
selection is refused for claims; explicitly allowing the mix yields an observation only.

**Promotion decisions.** Paired arms per `P-AB-1` (same decisions, prompts, grammar, stop rules and
verifier budget), N ≥ 100 per arm, test-retest of at least 2 runs (`pass^k`), and flag-state
attestation in the run header. A single-corpus, single-run number is an observation. Read
transcripts before trusting a surprising FA/FR change.
