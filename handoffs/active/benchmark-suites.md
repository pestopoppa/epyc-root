# Canonical Judge Suite Revamp — Replace a Saturated Instrument with Execution-Verified Ones

> **Fold destination** (BRF-T1-F7, BRF-T1-1, route 1a, 2026-11-02): renamed from `canonical-judge-suite-revamp.md`; absorbs 5 handoff(s) as `## Track:` sections at the end of this file (`agent-world-env-synthesis.md`, `mathsmith-hc-formalizer-eval.md`, `multi-file-coding-completion-capability.md`, `rlm-contested-claims-self-evaluation.md`, `tool-use-eval-contract.md`). The body above the first track is the former `canonical-judge-suite-revamp.md`.

**Status**: active. The CJ-1/CJ-3 corpora are acquired and CJ-1 is wired; the judge-verdict semantics (CJ-8/9/11/12) and the CJ-15 cascade fixture landed. Next: CJ-16 (§ Start here). Operator-authorised 2026-08-02.
**Row**: EVL-08
**Domain**: research-evaluation
**Scratch**: /mnt/raid0/llm/tmp/benchmark-suites
**Created**: 2026-08-03
**Categories**: benchmark_methodology, evaluation, routing
**Related (owns adjacent work — do NOT duplicate)**: [`scoring-infra-standardization.md`](eval-tower-program.md#track-scoring-infra-standardization) (Track 2 owns the exec-scorer + coding ladder + LCB contamination refresh), [`architect-model-selection-bench.md`](model-evaluation-queue.md) (owns the architect keep/drop verdict and its SWE/LCB arms), [`eval-tower-verification.md`](eval-tower-program.md) (owns E-era eval-pool registration)
**Tracked in**: [`research-evaluation-index.md`](research-evaluation-index.md) — index row added 2026-08-03 (operator-approved).

**Priority**: MEDIUM — T6 inference-ready (rank 49), 69 open, none blocked; the execution-verified judge suite is the instrument other evaluations depend on.

> **2026-11-29 Compaction Note:** Closed checkboxes (`75`) and historical prose/tracks were archived verbatim to [`../archived/2026-11-pre-reset/benchmark-suites.md`](../archived/2026-11-pre-reset/benchmark-suites.md). All active open boxes below are preserved intact (including multi-line wrapped text).

## Tasks

### CJ-1 — GPQA-Diamond (start here: unsaturated at this tier, zero acquisition cost)
- [x] **CJ-1e. Verify discrimination across ≥2 fleet models** [inference] — vendor keys already span the fleet ✅ 2026-12-28 RETIRED/SUPERSEDED (Operator A4 ratified; `FOLD: superseded`; GPQA MI210 pair compared retired Qwen3.6-35B-A3B and awaited retired Q38FN/Next-80B) [no-belief: retired/superseded]
      (27B 0.878 / 35B-A3B 0.860 / 122B 0.866 / Next-80B 0.729 / gemma4 0.823), so the local run's
      job is to confirm the ORDERING survives our Q8_0 + `enable_thinking=false` serving posture.
      Emit as `local_benchmarks.gpqa_diamond` under the same key as the vendor column.
      - **GPU pair + recipes prepared 2026-09-16 (run open):** champion `ef81196d5` binary
        `/mnt/raid0/llm/tmp/build-fold-ef81196d5/bin/llama-server` (sha256 `869effe5…`, under tmp/ — re-hash
        before launch), `env -u HSA_OVERRIDE_GFX_VERSION LD_LIBRARY_PATH=<that bin> taskset -c 184-191`.
        Arm A :18371 Qwen3.8-27B-Q8_0 + `-md Qwen3.8-27B-DFlash2-Q8_0 -ngld 99 --spec-type draft-dflash
        --spec-draft-n-max 8`; Arm B :18372 Qwen3.6-35B-A3B-MTP-Q8_0 `--spec-type draft-mtp --spec-draft-n-max 4`;
        both `-np 4 -c 49152 -t 8 -tb 8 -b 2048 -ub 2048 -ctk f16 -ctv f16 --device ROCm0 -ngl 99 -fa on
        --metrics --slots --no-kv-unified` (c=49152, not 16384, so each slot holds 8192-token answers — VRAM
        unmeasured; fall back to np=1). Thinking off via chat endpoint; assert `reasoning_chars == 0`. Full text in
        the design doc above.
      - **RUN 2026-09-16 (sub-gpu-runner), 11:28–14:01Z. Result: the ORDERING IS NOT RESOLVED at n=198.**
        **Evidence:** research `sub/gpu-runner-20260916`, commit `c72e5ad2` (on main as `8146880b`), `data/cj1e-gpqa-pair-20260916/`.
        Only summaries are committed; the GPQA question text and manifest stay out of git (canary).
        Runner `scripts/benchmark/cj1e_gpu_pair.py`, which drives `v7_quality_gate_runner.py` at `b1c7dedb`.
        **Setup:**
        - Manifest from `cj_gpqa_sample.py`: n=198/198, seed 42, `sample_ids_sha256 381ba365…`.
        - Both arms loaded at the planned **np=4, -c 49152**, so no fallback was needed.
          - Arm A peak VRAM 41.3 GiB (recipe_hash `29fbffc5…`).
          - Arm B peak VRAM 38.5 GiB (recipe_hash `92c97894…`).
        - Residency proven on both arms. Arms ran sequentially, under the GPU claim.
        - Arm A's peak KFD count was **2**. The most likely cause is a `rocm-smi` sample taken by this runner
          during the window, but that is not proven, so it is noted here.
        - `/props` reported a non-empty chat template on both arms. **`reasoning_chars == 0` and no `<think>`
          on all 396 rows.**
      · NEEDS-OWNER: Resolve the stale code pointer and create the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: A local report records GPQA Diamond results for at least two fleet models under the stated key and compares their ordering.

        | arm | correct/n | accuracy | truncated | wall | agg decode tok/s |
        |---|---|---|---|---|---|
        | Qwen3.8-27B-Q8_0 + DFlash2 | 152/198 | **76.8%** | 28 | 5,799 s | 127.7 |
        | Qwen3.6-35B-A3B-MTP-Q8_0 | 158/198 | **79.8%** | 8 | 3,352 s | 155.2 |

        **Paired analysis:**
        - Both arms correct on 69.2% of items.
        - Discordant pairs: 15 only-27B vs 21 only-35B.
        - **Exact two-sided sign test p = 0.405.**
        - The local point ordering (35B-A3B > 27B) is the reverse of the vendor ordering (0.878 vs 0.860),
          but the difference is **not resolvable**. The design doc's power table puts this at about 0.3–0.6
          even for a 5–7 pp gap.

        **Caveat:** the 27B arm truncated 28/198 answers at max_tokens 8192, against 8 for the 35B arm. Its
        accuracy is partly capped by the 8192-token answer budget under `enable_thinking=false`.

        **Per the design doc:** a null is a finding about the instrument, not a reason to add repeats.
        `local_benchmarks.gpqa_diamond` is emitted only if CJ-GATE adopts it.

        **Belief kernel:** the SC32 rows were written by the runner (`--belief-category CANDIDATE`), one
        `belief_measurements` row per arm in each `result.json`.

        **Box left open for the owner:** "verify discrimination" returned *not demonstrated*, and CJ-GATE
        decides adoption.
      - **2026-12-01 (Checkpoint #51 partial — box stays `[ ]` OPEN pending `CJ-GATE` adoption & E22 `Q38FN`/`Next-80B` runs; `epyc-inference-research` `871f21ef3`, `scripts/analysis/cj_fleet_discrimination_audit.py`, `tests/test_cj_and_akx13a.py` `8/8` pytest PASS, `repos/epyc-inference-research/data/c26-campaign-20261130/CJ-DISCRIMINATION-AND-AKX13A.json`):** Audit verdict **`DISCRIMINATED`** on retained `gpqa_diamond_cot` (`n=198`): `v9` `Qwen3.8-27B-Q8_0` (`81.31%`) vs `Qwen3.6-27B-MTP-Q8_0` (`74.24%`) resolves (McNemar `p=0.028817`) and `letter n=198` `122B` (`55.05%`) resolves vs `35B-A3B` (`43.43%`, `p=0.005918`) and `38-27B` (`42.42%`, `p=0.004626`), while same-era champion pair (`27B-DFlash2` `76.77%` vs `35B-A3B-MTP` `79.80%`) stays unresolved (`p=0.405032`, `28` vs `8` truncations); emitted `E22` launch recipes for `Q38FN` & `Qwen3-Next-80B`.

### CJ-2 — LiveCodeBench (contamination-resistant via date-windowing; all six models publish it)
- [x] **CJ-2a. Acquire corpus** — a **post-cutoff v5/v6 date window**, not the cached 2023-05→2024-03 Steps (absorb 2b/2c/2d): size the v6 window on disk before downloading (cached release 8.8G / 400 rows; 158G headroom); record the execution requirement (code_exec_scorer.py + code_execution dispatch exist); wire a representative sample by the existing hard-slice construction (n=53 precedent). ✅ 2026-12-07 DONE [no-belief: build/landing]
  - 2026-12-07 DONE (`/mnt/raid0/llm/datasets/livecodebench_v5_v6/`, `cj2a_manifest.json`): sized via HF API (`test5.jsonl` 557.7 MB + `test6.jsonl` 134.3 MB = 692 MB vs 622 GiB free), downloaded post-cutoff `livecodebench/code_generation_lite` `test5.jsonl` (`167` rows, `2024-09-22..2025-01-04`, sha256 `7f77571c...`) and `test6.jsonl` (`175` rows, `2025-01-04..2025-04-06`, sha256 `bb4c364f...`), and materialized `code_execution` stdin/stdout hard slices matching `questions_livecodebench_hard.json` (`questions_livecodebench_v6_hard.json` `n=60` sha256 `5e709a31...`, `questions_livecodebench_v5_hard.json` `n=57` sha256 `4f4ad108...`, and `questions_livecodebench_v6_v5_hard_n53.json` `n=53` `2025-01-04..2025-03-29`, `391` stdin test cases, `53/53` schema check PASS, sha256 `0e8a0c8f...`; bypassing broken `greengerong/leetcode` adapter stub). [no-belief: build/landing]
  - 2026-12-07 operator download triage: KEEP (active priority; schedule download sequentially when ready). [no-belief: operator-decision]
      release. **Execute jointly with `scoring-infra-standardization.md` 2d, which already owns this
      acquisition** — do not run two downloads (see [[feedback_no_concurrent_downloads_shared_host]]).
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: non-inference
      · done when: The post-cutoff corpus window is sized and acquired jointly with its existing owner, its execution requirement recorded, and a representative sample wired.
- **[declined: ws58 2026-11-03 content-review: merged into CJ-2a (size before download)]** **CJ-2b. Size on disk** — cached release measured at 8.8G / 400 rows; **v6 size unknown**.
      Measure BEFORE downloading if the API allows, and check it against 158G of headroom.
- **[declined: ws58 2026-11-03 content-review: merged into CJ-2a (execution requirement)]** **CJ-2c. Execution requirement** — substrate exists (`code_exec_scorer.py` + `code_execution`
      dispatch, `datasets` 5.0.0 installed). Record explicitly that the harness's *shipped* LCB
      adapter loads `greengerong/leetcode` (2,360 LeetCode problems) and its `code_execution` was a
      **stub with commented-out asserts** — the real stdin/stdout materialisation happened separately
      into `questions_livecodebench_hard.json`. Reuse that materialisation path; do not trust the
      adapter's default. Gate at-scale runs on 2a-iv isolation hardening.
- **[declined: ws58 2026-11-03 content-review: merged into CJ-2a (representative sample)]** **CJ-2d. Wire a representative sample** — reuse the existing hard-slice construction (n=53
      precedent) rather than authoring a new sampler.
- [ ] **CJ-2e. Verify discrimination across ≥2 fleet models** [inference] — the strongest candidate for
      cross-model coverage: `livecodebench_v6` is one of the three `universal_keys` and **every** text
      model reports it (0.839 / 0.804 / 0.804 / 0.789 / 0.566 / 0.771). Emit under a key that names
      the window (`livecodebench_v6`, or a distinct key if the local window differs — a different
      window is a **different benchmark key**, per the comparability constraint above).
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: A report compares at least two fleet models on the same local LiveCodeBench window under a window-specific benchmark key.
      - **2026-12-01 (Checkpoint #51 partial — box stays `[ ]` OPEN [`INSUFFICIENT_FLEET_RUNS_NEEDS_INFERENCE`]; `epyc-inference-research` `871f21ef3`, `scripts/analysis/cj_fleet_discrimination_audit.py`, `tests/test_cj_and_akx13a.py` `8/8` pytest PASS, `repos/epyc-inference-research/data/c26-campaign-20261130/CJ-DISCRIMINATION-AND-AKX13A.json`):** `0` retained runs exist for post-cutoff `livecodebench_v6` (awaiting `CJ-2a` corpus acquisition; launch recipes emitted for `27B-DFlash2` & `35B-A3B-MTP`); on cached historical `livecodebench_hard` (`n=53`), `7` retained runs (`26.42%–56.60%`) yield `historical_window_status=DISCRIMINATED` separating fleet Qwen models from `Laguna-2.1` (`p<=0.041389`).

### CJ-3 — BFCL (execution-verified tool use; would replace the 9-question LLM-judged proxy)
- [ ] **CJ-3d. Wire a representative sample** [inference] — note that the orchestrator's production tool path is
      the bespoke Python-REPL protocol (`TOOL()/CALL()/FINAL()`), **not** llama-server native
      function calling, and `ChatRequest.tools` is accepted-but-never-consumed. Decide deliberately
      whether the local BFCL run measures the production REPL path or the native-function-call path —
      they are different instruments and must not share a key. The tool-call parser is already pinned
      (`epyc-orchestrator` `22c476dd`; Qwen XML deliberately unparsed so a parse failure cannot
      masquerade as a quality gap).
      - **CJ-3d instrument choice, 2026-09-16 (sub-gpu-prep):** NOT an operator decision at this stage —
        default = native function-call path under key `bfcl_v3` (checker-only; the only path comparable to
        the published keys, which is CJ-3e's purpose); the production REPL path may be added later under its
        own key (e.g. `bfcl_v3_repl_local`). Adoption stays with the operator at CJ-GATE. Rationale: §3 of
        `docs/design/cj1-gpqa-sample-and-cj1e-gpu-pair.md` (research `b1c7dedb`). The fixed [26-case
        coverage manifest](../../data/benchmarks/bfcl-v3-cj3d-prep-20261104/README.md) preserves raw
        case/gold IDs and source hashes. It is not representative or scorable: bind the official V3
        checker and native-call transport/parser, validate positive and negative controls, and prove
        any multi-turn state requirements before use. A proposed [response adapter](../../proposed/cj567/openai_tool_calls.py)
        preserves ordered structured calls and distinguishes parse errors; its twelve synthetic tests pass,
        but the adapter is not wired to the upstream checker or a live transport. No benchmark result
        follows from this manifest.
      2026-11-19: [single-turn Python bridge](../../proposed/cj567/bfcl_native.py)
      binds the original official checker at Gorilla `70b6a4a2144597b1f99d1f4d3185d35d7ee532a4`,
      uses its OpenAI tool converter with collision-checked exact reverse name mapping,
      and posts input-only native HTTP requests. **9 integration tests + 12 adapter tests PASS**;
      positive controls cover all 10 selected Python single-turn cases, with negative
      argument/count controls, parser UNKNOWN and scripted HTTP-to-checker coverage.
      [Validation and source bindings](../../docs/evidence/bfcl-cj3d-native-bridge-20261119/qualification.json).
      This is software-control evidence, not fleet scoring or representativeness.
      Java/JavaScript extension (2026-11-19): official OpenAI FC language preprocessing
      and checker dispatch now cover all four selected language cases; **12 integration
      + 12 adapter tests PASS**, including wrong-name/value/missing-argument controls,
      native Boolean type rejection, exact reverse names and nonmutation. Source and
      validation bindings: [language qualification](../../docs/evidence/bfcl-cj3d-native-bridge-20261119/java-javascript.json).
      Parent remains open: implement official SQL and multi-turn state/execution
      paths for the remaining 12 cases, then ready live fleet capture.
      Prospective custody task: `VB-BFCL-NATIVE-WIRE`. [no-belief: model-free software controls]
      2026-11-19 SQL boundary: the pinned official evaluator explicitly skips SQL before
      scoring (`eval_runner.py` blob `1427f13bbadf5e452a61d94e35ca1aac1b846636`, lines 446–448).
      Routing these cases through its generic AST fallback would bypass that exclusion.
      [Source finding](../../docs/evidence/bfcl-cj3d-native-bridge-20261119/sql-boundary.json);
      24 existing controls PASS, including SQL refusal. Parent remains open; advance the
      official multi-turn execution path next. No SQL or fleet score claimed.
      2026-11-20 local CPU residency implementation: live capture now requires a
      PID-bound loopback transport, executable/library content bindings, prepared
      model inode mappings, exact launch argv, and durable before/after request
      proofs. **51 controls PASS** (38.897s). Scripted controls explicitly opt out;
      lost proof aborts before scoring.
      [Contract](../../docs/design/bfcl-local-residency.md) and
      [software qualification](../../docs/evidence/bfcl-cj3d-native-bridge-20261119/residency-20261120.json).
      Native CPU diagnostic contract (2026-11-20): model Qwen3.8-27B-Q8_0
      (`a680f44a06920e5d689774823782006aa3acc8db95750323373b24139b67e348`),
      production v10 build `ffc1bac82`, server SHA-256
      `4483bcfc92c5c3bb0005df31e1c668cb565d49f7b40ba94f4df5a126cbbb648c`.
      Stop-on-answer after the ten pinned multi-turn coverage cases; stop-on-futility
      at first UNKNOWN/transport/custody failure, STOP or grant deadline. No retry
      or redraw, no representative score; gate-class = futility-only. Smoke uses
      one synthetic noncohort native-tool request, at most 24 generated tokens.
      2026-11-20: dedicated native CPU worker published as
      `codex-bfcl-cj3d-27b-v1-20261120`; **smoke PASS**, rc=0, one synthetic
      noncohort request with before/after residency proofs on four CPU cores.
      **5 launcher controls PASS**, including unique-attempt isolation and the
      exact rowflow native-result output. Two smoke integration failures were fixed
      before publication (missing native result, then stale smoke completion).
      [Launcher qualification and content-bound evidence](../../docs/evidence/bfcl-cj3d-native-bridge-20261119/fleet-launcher-20261120.json).
      2026-11-20 live multi-turn verdict: `codex-bfcl-cj3d-27b-v1-20261120`
      ended **rc=1, INCONCLUSIVE**: HTTP timeout on the first case; terminal
      `RESULT.json` absent, `ABORTED.json` reports completed=0. The intact
      121-record hash chain contains 25 exposures, 24 responses and 25 before /
      24 after residency records, then aborts without a checker verdict.
      Completed=0, known=0, exposed UNKNOWN=1, unexposed=9, passed known
      verdicts=0; **no quality score**. [Verdict and SHA-256 source bindings](../../docs/evidence/bfcl-cj3d-native-bridge-20261119/multi-turn-verdict-20261120.json).
      No retry/redraw; parent stays open. Repair and offline-test prospective
      request budgeting before separately declaring any fresh multi-turn exposure.
      [belief: cc]
      Granted work captures the ten selected multi-turn cases; this smoke supplies
      no BFCL quality score. Parent stays open for the live coverage verdict and
      durable single-turn fleet capture; SQL remains excluded by the official evaluator.
      [no-belief: transport qualification; no benchmark quality claim]
      2026-11-20 single-turn fleet extension: the dedicated worker now selects an
      explicit fourteen-case Python/Java/JavaScript cohort, rejects SQL, duplicate
      IDs, truncated cohorts and unknown cohort names, and preserves the multi-turn
      default. **61 capture/checker/residency/worker/adapter controls PASS** (30.428s).
      Separate immutable inputs and launcher prepared for
      `codex-bfcl-cj3d-single-27b-v1-20261120`; `publish_row.py --smoke-now`
      **smoke PASS**, rc=0, CPUs 116–119, one synthetic noncohort native request
      completed with residency proofs. The row is published; no BFCL score claimed.
      [Source and input bindings](../../docs/evidence/bfcl-cj3d-native-bridge-20261119/single-turn-fleet-20261120.json).
      Parent remains open for live coverage verdicts.
      [no-belief: software controls; no benchmark quality claim]
      2026-11-20 republication: the single-turn row's prior PASS had no READY
      manifest. Publisher repair refused (no FAIL record); republishing through
      `publish_row.py --smoke-now` returned **SMOKE PASS and PUBLISHED**, rc=0,
      CPUs 116–119 at 04:55Z. [Input and native-smoke content bindings](../../docs/evidence/bfcl-cj3d-native-bridge-20261119/single-turn-republication-20261120.json).
      No manual READY edit, full cohort run or quality verdict; disappearance cause
      unestablished. The fourteen-case diagnostic is again published for granted work.
      2026-11-20 supported-frame publication: `codex-bfcl-cj3d-supported-27b-v1-20261120`
      **SMOKE PASS and PUBLISHED**, rc=0, CPUs 116–119, one synthetic noncohort
      native request with before/after residency proofs. Immutable 120-case bundle
      reconstructs original V3 sources (20 per six strata); worker includes the
      repaired 8,312-second request budget. Model inode matches its previously
      hashed identity; server and all build-library hashes checked offline.
      Conservative overlap with earlier coverage selection: **3 IDs** (`java_1`,
      `javascript_1`, `parallel_1`); none exposed at the 11:24:09Z journal snapshot,
      but running coverage may expose them later. No exclusions/redraws; aborted
      multi-turn cohort unchanged. [Publication and content bindings](../../docs/evidence/bfcl-cj3d-native-bridge-20261119/supported-frame-publication-20261120.json).
      Parent remains open for live verdict; separate key
      `bfcl_v3_native_supported_frame_local`, per-stratum counts only; no quality score.
      [no-belief: transport smoke and publication; no benchmark quality claim]
      2026-11-20 supported-frame verdict: **INCONCLUSIVE**, rc=0, native
      result is partial. Java: 15 completed, 14 known, 1 UNKNOWN, 6 passed;
      JavaScript, multiple, parallel, parallel_multiple and simple: each 0
      completed / known / UNKNOWN / passed. `java_90` stopped at parse error
      (`finish_reason is not tool_calls`). The 120 known verdict requirement
      was not met: no success-rate estimate or pooled score. No retry, redraw
      or continuation of this cohort. RESULT.json SHA-256
      `b130bfd75c1f4071bd8bfc9bfe976a1a14ac50839fdf2d1e8b90fdefa0f28b24`;
      filed verdict and receipt `filing-done/codex-bfcl-cj3d-supported-27b-v1-20261120`
      under `/mnt/raid0/llm/tmp/compute-flags/`. Alert acknowledged; parent
      remains open. [belief: cc]
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · done when: A representative BFCL sample is wired and evaluated under the documented instrument and its distinct benchmark key.

      2026-11-20 single-turn live verdict: `codex-bfcl-cj3d-single-27b-v1-20261120`
      ended **rc=1, INCONCLUSIVE**: timeout at `parallel_multiple_0`; terminal
      `RESULT.json` absent. Completed=8, known=8, passed known=8; exposed
      UNKNOWN=1, unexposed=5 of 14. Nine intact chains (60 records) bind
      9 exposures, 8 responses, 9 before/8 after residency proofs and 8 original
      checker verdicts. These are interrupted diagnostic counts, **no quality score**.
      No retry/redraw; parent remains open for representative coverage.
      [Verdict and source SHA-256 bindings](../../docs/evidence/bfcl-cj3d-native-bridge-20261119/single-turn-verdict-20261120.json).
      [belief: cc]
- [x] **CJ-3e. Verify discrimination across ≥2 fleet models** [inference] — this is the highest-value fix in the ✅ 2026-12-28 RETIRED/SUPERSEDED (Operator A4 ratified; `FOLD: superseded`; BFCL second-arm contract pinned exclusively to retired Qwen3.6-35B-A3B-MTP-Q8_0 (c1283d8b)) [no-belief: retired/superseded]
      set: the published BFCL evidence is **unrankable today** (122B reports `bfcl_v4` 0.722,
      Next-80B reports `bfcl_v3` 0.703 — two keys, no comparison). A single local run under ONE key
      across ≥2 models resolves that. Baseline to beat: `tool_compliance_local`, 70.4–85.2%.
      Native second-arm diagnostic contract (2026-11-20): Qwen3.6-35B-A3B-MTP-Q8_0
      (`c1283d8b80c3e38b2735ddbc9766d3b3126f44d6c484be419d4e101d09a76131`),
      production v10 source `ffc1bac82eeca6f9099e1ccd9ba49703c460a115`, CPU native
      `bfcl_v3`; identical fourteen supported Python/Java/JavaScript single-turn coverage
      IDs as `codex-bfcl-cj3d-single-27b-v1-20261120`. Higher known passed count is
      better within these IDs only; no representative score, baseline or adoption claim.
      Stop at fourteen cases, first UNKNOWN, transport/custody failure, STOP or deadline;
      no retries or redraws. Missing terminal or any UNKNOWN forbids a quality conclusion.
      Publish-time smoke uses one synthetic noncohort request with 24-token bound.
      Row `codex-bfcl-cj3e-single-35b-v1-20261120` published: **smoke PASS**,
      rc=0 on four CPUs (116–119), one synthetic request; no cohort score.
      [Publication bindings](../../docs/evidence/bfcl-cj3d-native-bridge-20261119/second-arm-35b-20261120.json).
      Single-turn second-arm result (2026-11-20), row
      `codex-bfcl-cj3e-single-35b-v1-20261120`: rc=0, complete=14, known=14,
      UNKNOWN=0, passed=13, failed=1 (`java_1`). All fourteen exclusive chains
      validate (98 records), including fourteen before/after CPU PID/socket/model/build
      proofs and original-checker verdicts; terminal agrees. Filed **INCONCLUSIVE**
      for fleet discrimination: 27B reference lacks a terminal and has one UNKNOWN.
      No representative score or fleet quality comparison; no retry/redraw. Parent
      remains open for the independent supported-frame arms.
      [Hashed terminal and journal findings](../../docs/evidence/bfcl-cj3d-native-bridge-20261119/second-arm-single-turn-verdict-20261120.json). [belief: cc]
      Separately declared 120-ID supported-frame second arm (2026-11-20):
      `codex-bfcl-cj3e-supported-35b-v1-20261120`, same 35B model/build above,
      identical frozen six-stratum selection as the 27B supported-frame arm
      (selection SHA-256 `4b45552622e4d7d612cca4331a1092aeb491013e5c79bd836d845579e2b30616`).
      Explicit key `bfcl_v3_native_supported_frame_local`; higher per-stratum known
      pass fraction is better. Fixed temperature 0, seed 20261031, max_tokens 4096,
      timeout 8312s. Require both arms complete with 120 known verdicts for any
      descriptive comparison: stop-on-answer when both arms have 120 known verdicts;
      stop-on-futility on first UNKNOWN, custody/transport/checker failure, STOP or
      deadline; gate-class = futility-only. No retries/redraw/continuation. Conditional single-arm
      uncertainty bounds do not establish fleet-difference power; no formal
      discrimination, full-BFCL, baseline-beating or adoption claim. All coverage-selected
      overlap disclosed conservatively before publication; no exclusion or tuning.
      Publisher smoke **PASS**, rc=0, CPUs 116–119, one synthetic noncohort request;
      row published. No cohort score; parent CJ-3e remains open for complete results.
      [Second-arm contract and publication bindings](../../docs/evidence/bfcl-cj3d-native-bridge-20261119/supported-frame-second-arm-35b-20261120.json).
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: A report compares at least two fleet models on the same BFCL key and records the stated diagnostic coverage.
      - **2026-12-01 (Checkpoint #51 partial — box stays `[ ]` OPEN [`INSUFFICIENT_FLEET_RUNS_NEEDS_INFERENCE`]; `epyc-inference-research` `871f21ef3`, `scripts/analysis/cj_fleet_discrimination_audit.py`, `tests/test_cj_and_akx13a.py` `8/8` pytest PASS, `repos/epyc-inference-research/data/c26-campaign-20261130/CJ-DISCRIMINATION-AND-AKX13A.json`):** `0` complete fleet arms exist on `bfcl_v3_native_supported_frame_local` (`27B`: `15/120` completed, `14` known, `6` passed, `java_90 UNKNOWN`; `35B`: `5/120` completed, `4` known, `3` passed, `java_85 UNKNOWN`; single-turn `35B` `13/14` vs `27B` `8/14` incomplete); launch recipes emitted pending `parse_error` fix.

### CJ-5 — Cross-cutting
- [ ] **CJ-5a. Record every result under an explicit benchmark key** [inference] in the _(2026-12-24 triage: offline code/Colab done; awaits local inference/validation — handoffs/active/benchmark-suites.md:285. CJ-5a records the implemented registration guard and 22 controls; registration awaits eligible CJ-GATE results.)_
      `public_benchmarks.yaml` schema (`local_benchmarks:` for our runs, `absent_from_card:` where a
      model does not report it). Never merge two keys under one axis name.
      - **2026-11-20 registration controls:** lane-local
        `proposed/cj567/public_benchmark_registration.py` validates the existing v1 catalog and
        emits review fragments under exact `local_benchmarks` keys with explicit vendor-absence
        disclosures and source pins. All 22 synthetic controls pass; the current orchestrator
        catalog passes (7 models, 21 keys). No priors changed or candidates adopted. Usage and
        limits: `proposed/cj567/PUBLIC-REGISTRATION.md`. CJ-5a remains open for eligible cohort
        results to be recorded following CJ-GATE; this is an implemented schema guard, not a
        claim that pending measurements exist.
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: non-inference
      · done when: Eligible results are recorded under explicit benchmark keys with vendor absences disclosed and distinct axes kept separate.
- **[declined: ws58 2026-11-03 content-review: merged into CJ-GATE as its reporting requirement]** **CJ-5b. Report the saturation and spread statistics for every candidate**, not just the mean:
      both-perfect fraction, fleet range, and a paired significance test on the sharpest pair. A
      candidate that ranks by mean but is 70% saturated has not passed criterion 1.
- **[declined: ws58 2026-11-03 content-review: merged into CJ-GATE (the same operator decision)]** **CJ-5c. Decide the fate of the existing 79-question suite** — retire, retain as a regression
      tripwire, or re-tier with harder questions. It is still the instrument behind
      `benchmarks/prompts/v1/*.yaml` and the 2026-05-04 anchor; deleting it silently would break
      comparability with that anchor. Propose, do not execute.

### CJ-6 — IFBench (execution-verified precise instruction following; NEW 2026-08-15, intake-1147)
- [x] **CJ-6a. Acquire the corpus** [inference] — `allenai/IFBench`, Apache-2.0 code, ODC-BY data. 300 prompts / Steps (absorb 6b/6c/6d/6f): record size on disk in the CJ table; scoring is judge-free, network-free, sampling-free (only generation needs the fleet); wire a representative sample through our generation harness handing the scorer prompt-keyed JSONL; pin the repo by commit SHA and pre-seed NLTK data before the first run. _(2026-12-24 triage: offline code/Colab done; awaits local inference/validation — handoffs/active/benchmark-suites.md:308. docs/evidence/ifbench-cj6a-v7-20261120/verdict.json records acquired corpus and an unresolved generation timeout.)_ ✅ 2026-12-28 DONE (`FOLD: wired@EIR@664b07913`, `9/9` pytest + `ruff` clean) [belief: cc]
  - **2026-12-28 CLOSED (S2 Pure-CPU `:8074` `DS41F-1214` on `v14.1@3c53936fc`, `EIR@664b07913`, `scripts/benchmark/run_cj6a_ifbench_ds41f.py`, `data/2026-12-28/CJ-6A-IFBENCH-DS41F-300.json`):** Pinned `allenai/IFBench` (`36e538d6c7fd`, `8.795 MiB` on disk, Apache-2.0 code / ODC-BY data; corpus SHA-256 `d2ada7da94a38cfe406351614c4e686846ed2da6d1b339db95fa5ead19554a4a`, `300` prompts / `344` constraints / `58` IDs), pre-seeded offline NLTK corpus (`/mnt/raid0/llm/cache/ifbench-nltk`, `159` verified manifest files) + isolated evaluator venv (`/mnt/raid0/llm/venvs/ifbench-eval`), and completed **300/300** exact-joined responses (`0` errors, `temp=0`, `seed=20261031`, `enable_thinking=False`, `max_tokens=4096`) scored by official network-denied `run_eval.py`: **prompt strict = `36.67%` (`110/300`)**, **instruction strict = `39.83%` (`137/344`)**, **prompt loose = `40.33%` (`121/300`)**, **instruction loose = `43.31%` (`149/344`)** (descriptive single-arm baseline; no model delta claimed).
      344 constraint instances / 58 distinct constraint ids (independently re-derived from the
      released data, every registry entry exercised).
      First wiring arm [inference]: Qwen3.8-27B-Q8_0, model SHA-256
      `a680f44a06920e5d689774823782006aa3acc8db95750323373b24139b67e348`, official root corpus
      SHA-256 `d2ada7da94a38cfe406351614c4e686846ed2da6d1b339db95fa5ead19554a4a`, temperature 0,
      seed 20261031, reasoning off, max 4096 tokens. CPU quarter; est 14400 s is a provisional
      window budget, not a completion guarantee. Report per-prompt dispositions and strict/loose
      outcomes; no model delta is claimed from this arm. Stop at 300 accounted prompts, first
      unresolved exposed request, STOP, or the deadline; never redraw an exposed prompt.
      Stop-on-answer when all 300 valid prompt responses have exact-joined and both official
      scorers finish. Stop-on-futility on an unresolved exposed request or insufficient remaining
      time for the next request and cleanup. Gate-class = futility-only at interim looks; the
      single arm is descriptive and has no formal promotion gate.
      2026-11-19 qualification: `codex-ifbench-cj6a-27b-v4-20261104` published after
      four-CPU native smoke PASS (140–143, rc=0). Restored the pinned source worktree,
      bound model verification before the grant, refreshed runtime seals, and preserved
      the required smoke environment through sudo. [Qualification hashes and patch](../../docs/evidence/ifbench-cj6a-readiness-20261104/qualification-20261119.json).
      Full run `codex-ifbench-cj6a-27b-v4-20261104` ended 2026-11-19T07:12:27Z,
      rc=1: `worker.py` raised `RuntimeError: grant missing` before generation.
      Observed coverage: **0/300 valid responses, 0 exposure records** (`run/` empty);
      strict/loose scores **UNKNOWN**, paired delta UNCOMPUTED, adoption UNCLAIMED.
      Verdict: **inconclusive (infrastructure failure)**; generation-to-scorer wiring
      remains open. Repair full-mode grant lookup/propagation before a successor row.
      Evidence: `/mnt/raid0/llm/tmp/canonical-judge-suite-revamp/ifbench-v3-cj6a-20261104/ws58-launcher.out`
      SHA-256 `8ac096aad1375947b344a08a3e9a6e8bdeb13b7d35dc01aab31d2029fb7eebf7`; grant end record
      `/mnt/raid0/llm/tmp/compute-flags/grants/codex-ifbench-cj6a-27b-v4-20261104.ended`
      SHA-256 `31fc9e6799569b3bec0bfb33022daf292f52e5ab2725ba6eccfe2695ef65f1d2`. [no-belief: failed before any benchmark exposure]
      2026-11-19 successor qualification: repaired empty grants-directory propagation
      and lookup in both IFBench workers; full-mode regression preflight PASS
      (16 lookup cases, eight clean-environment bridge cases, no cohort exposure).
      Published **codex-ifbench-cj6a-27b-v5-20261119** after native four-CPU
      smoke **PASS**, CPUs 140–143, rc=0 at 10:54:15Z.
      [Patch, runtime SHA-256 bindings and PASS receipt](../../docs/evidence/ifbench-grant-repair-20261119/qualification.json).
      Full benchmark scores remain UNKNOWN; parent stays open pending full wiring.
      CJ-6e runtime has the same repair; publish its successor next.
      [no-belief: infrastructure repair and synthetic qualification only]
      2026-11-19 v5 full run: **inconclusive**, rc=75 at 22:45:49Z;
      **28/300 valid responses, 28 exposures**, indices 0–27, all finish reasons
      `stop`, zero unresolved exposures. Exact prompt and native-response hash/content
      joins passed for all 28. Stopped before the next request to preserve the
      full 1200-second request timeout and cleanup reserve; the grant ended at 23:06Z.
      Strict/loose **UNKNOWN**, paired delta UNCOMPUTED, adoption UNCLAIMED.
      [Verdict and original-file SHA-256 bindings](../../docs/evidence/ifbench-cj6a-v5-20261119/verdict.json).
      Preserve exposure/result/native triples for a successor that skips indices 0–27;
      never redraw them. The server drain receipt confirms child exit rc=0.
      The idle-held alerts are historical: the row has ended and released its grant;
      the worker capped generation at eight threads despite a 48-CPU allocation.
      Next: qualify a continuation with CPU allocation matched to actual usage and
      immutable original records, then publish; parent remains open. [belief: cc]
      Continuation **codex-ifbench-cj6a-27b-v6-20261119** published with native
      four-CPU smoke **PASS** at 2026-11-19T23:05:40Z (140–143, rc=0).
      Eight physical cores plus SMT siblings, eight generation threads; resumable
      window-end partials, provisional remaining budget 36000 s. Original 84 files
      for prompts 0–27 are sealed; valid stored responses are verified and skipped.
      One valid continuation control accepted; five corruption controls rejected.
      [Runtime patch, hashes and qualification](../../docs/evidence/ifbench-cj6a-v6-20261119/qualification.json).
      Full strict/loose scores remain UNKNOWN; no paired delta or adoption claimed.
      [no-belief: synthetic qualification; full continuation not yet measured]
      No-redraw successor **codex-ifbench-cj6a-27b-v7-20261120** published after
      native four-CPU smoke **PASS**, rc=0 at 2026-11-20T00:25:51Z (116–119).
      Validated and sealed all **36** retained exposure/result/native-response triplets
      (108 files, indices 0–35); every original prompt, runtime binding, digest,
      content and `stop` finish reason matched. No unresolved exposure; continuation
      skips all preserved responses. Source remains pinned at `1c40f0c10d9b5c5c2f10a175a28007ebb64f7f4d`.
      Eight-core reservation (0–7) matches eight generation threads; resumable windows,
      provisional 36000-second estimate. v6 was already filed partial, not re-filed.
      [Qualification and original-file SHA-256 bindings](../../docs/evidence/ifbench-cj6a-v7-20261120/qualification.json).
      Full strict/loose UNKNOWN, paired delta UNCOMPUTED, adoption UNCLAIMED;
      parent stays open pending 300-response official scoring.
      [no-belief: engineering qualification and synthetic smoke only]
      v7 full run ended **2026-11-20T10:26:34Z, rc=75**: **36/300 valid
      responses, 37 exposures**, zero newly completed responses. Prompt index **36**
      has `TimeoutError('timed out')`, an immutable UNKNOWN disposition and no native
      response. This is an **unresolved-exposure stop**, not a resumable window-end
      partial: the declared no-redraw rule prevents a successor from completing this
      cohort. Preserve all original records; do not republish the same cohort.
      Server drain receipt: drained=true, rc=0. Strict/loose **UNKNOWN**, paired delta
      UNCOMPUTED, adoption UNCLAIMED. Parent stays open; acquisition is complete but
      generation-to-scorer wiring has not passed. The automated partial filing and
      FILED receipt already existed and were not rewritten.
      [Verdict and original-file SHA-256 bindings](../../docs/evidence/ifbench-cj6a-v7-20261120/verdict.json).
      Next: diagnose the request timeout and test a capture repair offline before
      proposing any new exposure protocol. [belief: cc]
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: The pinned IFBench corpus is acquired, sized, wired to the scorer, and the representative generation arm is reported.
  - 2026-12-25 S3 offline corpus acquisition & scorer wiring (`epyc-orchestrator@f52dab14b`): acquired official `allenai/IFBench` (`36e538d6c7fd`, Apache-2.0 code / ODC-BY data) to `/mnt/raid0/llm/cache/ifbench/` (`8.8 MiB` repo; `data/IFBench_test.jsonl` = `421,499 B`, verified exact SHA-256 `d2ada7da94a38cfe406351614c4e686846ed2da6d1b339db95fa5ead19554a4a`, `300` prompts / `344` constraint instances / `58` distinct constraint IDs; receipt `/mnt/raid0/llm/tmp/cj6a_ifbench_receipt.json`). Landed `scripts/benchmark/ifbench_scorer_adapter.py` + `tests/unit/test_cj6a_ifbench_corpus_and_scorer.py` (`9` passed, `1` skipped pending `IFBench/requirements.txt` in isolated venv, `0` ruff). Box stays `[ ]` pending the 300-prompt generation wiring arm [inference].
- [x] **CJ-6e. Record the noise floor BEFORE wiring, not after the first false alarm.** [inference] At n=300: one ✅ 2026-12-28 RETIRED/SUPERSEDED (Operator A4 ratified; `FOLD: superseded`; IFBench paired second arm pinned exclusively to retired Qwen3.6-35B-A3B-MTP-Q8_0) [no-belief: retired/superseded]
      item = 0.33pp; single-arm 95% CI ≈ ±5.6pp; **unpaired cross-arm ≈ ±8.0pp**. Score **PAIRED** on
      the same 300 prompts via `scripts/autopilot/paired_stats.py` (McNemar already unified in
      [`eval-tower-verification.md`](eval-tower-program.md) ✅ 2026-07-29), or report no delta at
      all.
      Second fleet arm [inference]: Qwen3.6-35B-A3B-MTP-Q8_0, model SHA-256
      `c1283d8b80c3e38b2735ddbc9766d3b3126f44d6c484be419d4e101d09a76131`, CPU,
      row `codex-ifbench-cj6e-35b-20261119`; identical original 300 prompts, source commit,
      temperature 0, seed 20261031, reasoning off, max 4096 tokens and pinned offline scorer
      as CJ-6a. Higher strict/loose pass rates are better. Stop at 300 accounted prompts,
      STOP/deadline or the first unresolved exposure; never redraw. Stop-on-answer: complete
      exact-joined 300-prompt official strict/loose scores; stop-on-futility: unresolved exposure
      or insufficient remaining request/cleanup budget. Estimate 14400 s is provisional.
      Predeclared worst-case normal 95% halfwidths: single-arm 5.658pp, independent-arm
      difference 8.002pp; one prompt 0.333333pp. These describe sampling uncertainty,
      not measured generation repeatability. No interim efficacy gate or adoption claim.
      Pair only after both full arms finish, joining exact prompts and applying the existing
      `epyc-orchestrator/scripts/autopilot/paired_stats.py` McNemar separately to official
      strict and loose prompt outcomes. Incomplete pairing means no cross-model delta.
      2026-11-19: second arm published; native four-CPU smoke PASS (140–143, rc=0).
      [Input hashes, predeclared uncertainty and smoke receipt](../../docs/evidence/ifbench-cj6e-paired-readiness-20261119/qualification.json).
      Full second-arm run `codex-ifbench-cj6e-35b-20261119` ended
      2026-11-19T07:13:09Z, rc=1: `worker.py` raised `RuntimeError: grant missing`
      before generation. Observed coverage: **0/300 valid responses, 0 exposure records**
      (`run/` empty). Strict/loose scores **UNKNOWN**; paired overlap with CJ-6a **0/300**,
      paired delta **UNCOMPUTED**; no discrimination or adoption claim.
      Verdict: **inconclusive (infrastructure failure)**. The predeclared uncertainty
      bounds do not measure repeatability; CJ-6e stays open for complete capture and
      paired scoring. Repair full-mode grant lookup/propagation before successor rows.
      Evidence: `/mnt/raid0/llm/tmp/canonical-judge-suite-revamp/ifbench-cj6e-35b-20261119/ws58-launcher.out`
      SHA-256 `63fff0cb8aa43209b687ab551db6387949c664e9cacd96072361863d71ab8c19`; grant end record
      `/mnt/raid0/llm/tmp/compute-flags/grants/codex-ifbench-cj6e-35b-20261119.ended`
      SHA-256 `91d9b428120bc70e8fa46ef9cf8e6f9eee07437bd75c694c968caf03703b1e4e`. [no-belief: failed before any benchmark exposure]
      2026-11-19 successor: `codex-ifbench-cj6e-35b-v2-20261119` published with repaired
      grant propagation and refreshed input seals; native four-CPU smoke **PASS**, CPUs
      140–143, rc=0 at 10:57:13Z, one synthetic noncohort result. Paired first arm is now
      `codex-ifbench-cj6a-27b-v5-20261119`. Full coverage/scores and paired delta remain
      UNKNOWN pending both complete captures; parent stays open.
      [Successor bindings and smoke receipt](../../docs/evidence/ifbench-cj6e-paired-readiness-20261119/qualification-v2.json).
      [no-belief: infrastructure qualification and synthetic smoke only]
      2026-11-20 v2 verdict: **inconclusive**, rc=75 at 00:00:50Z. Captured
      **76/300 exact-prompt-joined valid responses**, 76 exposures, 0 unresolved exposures,
      224 unexposed prompts; 3 responses ended at the token limit. Response-file and
      exposure hashes and native response text match all 76 captures. The worker stopped
      before the next request to retain its full timeout/cleanup reserve in the 75-minute
      grant; server drain completed (rc=0). Strict/loose scores **UNKNOWN**, paired delta
      **UNCOMPUTED**; CJ-6e remains open, with no discrimination or adoption claim.
      IDLE-HELD warnings occurred with an 8-thread server in a 48-CPU reservation; these
      warnings alone do not establish a hang. Next: preserve all 76 captures without
      redraw, restore the pinned source worktree, and publish a continuation with CPU
      reservation matched to actual server threads. The row result and FILED receipt
      are written; its three alerts are acknowledged. Source worktree retired before
      filing; raw captures retained by the row keep-globs.
      [Hashed v2 verdict and capture inventory](../../docs/evidence/ifbench-cj6e-paired-readiness-20261119/verdict-v2.json)
      (SHA-256 `f6c8ff19226572e81b7b1593973d7241e3af465c6213dadd5325e55598cfdf85`).
      [belief: cc]
      2026-11-20 continuation: `codex-ifbench-cj6e-35b-v3-20261120` published;
      native four-CPU smoke **PASS**, CPUs 116–119, rc=0 at 00:18:58Z.
      Restored source `1c40f0c10d9b5c5c2f10a175a28007ebb64f7f4d`;
      validated and sealed all **76** prior capture triplets against their recorded hashes
      and original prompts, with zero unresolved exposures and 224 unexposed prompts.
      Full reservation is **8 CPUs (8–15), 8 server threads**, resumable at window ends;
      existing captures are skipped and unresolved exposures stop without redraw.
      Strict/loose **UNKNOWN**, paired delta **UNCOMPUTED**, adoption **UNCLAIMED**.
      [Continuation input bindings and smoke receipt](../../docs/evidence/ifbench-cj6e-paired-readiness-20261119/qualification-v3.json).
      [no-belief: engineering qualification and synthetic smoke only]
      2026-11-20 v3 verdict: **partial**, rc=75 at 11:43:46Z. Added **83**
      valid captures, preserving all 76 prior captures: **159/300 exact-prompt-joined
      valid responses**, 159 exposures, 0 unresolved exposures, 141 unexposed;
      5 responses ended at the token limit. Stopped before another request to
      preserve timeout/cleanup reserve; server drained (rc=0). Auto-filed receipt
      retained; alert acknowledged. Strict/loose **UNKNOWN**, paired delta
      **UNCOMPUTED**; no discrimination, repeatability or adoption conclusion.
      [Verdict and source SHA-256 bindings](../../docs/evidence/ifbench-cj6e-paired-readiness-20261119/verdict-v3.json).
      CJ-6e remains open; preserve all 159 captures without redraw. [belief: cc]
      Continuation `codex-ifbench-cj6e-35b-v4-20261120`: **SMOKE PASS and
      PUBLISHED**, rc=0 at 11:47:16Z, CPUs 116–119, synthetic noncohort request.
      Validated all 159 capture triplets, original prompts and prior seals offline;
      immutable continuation seal covers indices 000–158. Remaining 141 prompts
      retain original order; first unresolved exposure stops without redraw.
      Source and model identity unchanged; full mode retains 8 server threads
      on 8 physical cores. [Publication and content bindings](../../docs/evidence/ifbench-cj6e-paired-readiness-20261119/qualification-v4.json).
      [no-belief: continuation qualification and synthetic smoke only]
      2026-11-20 v4 verdict: **partial**, rc=75 at 12:16:06Z. Added **24**
      valid captures: **183/300 exact-prompt-joined valid responses**, 183 exposures,
      zero unresolved exposures, 117 unexposed; 6 responses ended at the token limit.
      Prior 159-capture seal verified; all 183 triplets match their recorded hashes,
      original prompt identities and native response text. Window reserve stopped the
      next request; server drained (rc=0). Strict/loose **UNKNOWN**, paired delta
      **UNCOMPUTED**; no discrimination or adoption claim. Receipt filed and alert
      acknowledged. Preserve all captures without redraw; validate immutable records
      before any continuation. [Verdict and source bindings](../../docs/evidence/ifbench-cj6e-paired-readiness-20261119/verdict-v4.json). [belief: cc]
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: The noise floor and paired comparison on the same 300 prompts are reported, or no delta is claimed.

### CJ-7 — judge-free suite designs from the oh-my-pi / edit-format cohort (2026-08-18)
- [ ] **CJ-17 — Repoint the judge before running anything** [inference] (offline BEAM plumbing 100% done EIR@f4456cadc; awaits compute-gated agreement run) (intake-1330#record; numbered CJ-11 until 2026-09-30,
  - **2026-12-25 S4 Colab Wave 6 Pack 1B Stage-1 COMPLETE (`EIR@b9b79a3ad`: `data/s4-colab-wave6-pack1b/cj17_summary.json`):** `n=120` stratified BEAM 100K answers (`40 full / 40 rag / 40 trace`, `318` criteria, `40` question clusters): `Qwen4-35B-A3B-Q4_K_M` local judge (same-family caveat recorded) vs separate-family `gemma-3-12b-it`: `exact_criterion_agreement = 55.66%` (CI95 `[42.4%, 71.0%]`), **`cohen_kappa = 0.2652`** (CI95 `[0.122, 0.454]`), with **`120 vs 9` (`13.3×`) directional calibration asymmetry** (`0/1: 65, 0.5/1: 55` vs `1/0: 6, 1/0.5: 3`). Box stays `[ ]` open for `gpt-4.1-mini` + human anchor pass.
      which collided with the closed CJ-11 above: a pre-2026-09-30 "CJ-11 judge binding" citation means this box). One edit at
      `src/llm.py:61-64` (`model_url` + `model_name`) fixes the judge AND the LIGHT scratchpad path
      together. Then check agreement on a stratified sample against the `gpt-4.1-mini` verdicts and
      against a human pass. Also pass `probing_question` through in all ten `evaluate_*` functions —
      the prompt already demands a responsiveness check it cannot perform. **The plumbing/prompt
      half is zero-compute and is a prerequisite for any citable local BEAM number; the
      agreement measurement is COMPUTE-GATED — filed, not run.**
      **Acceptance clause (CJ-18b, 2026-10-21):** each judged comparison records the judge family and each
      arm family and carries the judge-arm CAPA row (discrete CAPA per `scripts/typed_decisions/cj18_judge_affinity.py`);
      a same-family judge is permitted but flagged. The recorded 27B versus 35B-A3B head-to-head used one Qwen-family
      judge over Qwen-family arms (intake-2323#record).
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: The judge and probing-question plumbing are corrected and the specified stratified judge and human agreement report includes judge-family affinity.

## Decision gate (OPERATOR)
  - 2026-12-24 progress (`epyc-inference-research@f4456cadc`): completed 100% zero-compute BEAM plumbing (`--model-url`/`--model-name`, 10-ability `probing_question` pass-through, CJ-18b `judge_family`/`judge_model`/`judge_url`, same-family flagging, resume guard; 163/163 BEAM pytest PASS, ruff 0, `bash -n` 0). Remains `[ ]` solely for compute-gated agreement run.
- [x] **CJ-GATE. Which suites to adopt is an OPERATOR decision, not the executor's.** [operator-decision] Once CJ-1…CJ-4 The package reports for every candidate (absorbs CJ-5b) the both-perfect fraction, fleet range and a paired significance test, not only the mean; and it decides the fate of the existing 79-question suite — retire, keep as a regression tripwire, or re-tier (absorbs CJ-5c). ✅ 2027-01-02 OPERATOR DECIDED (`RULING-20270102-002` — CLOSED/SUPERSEDED: keep legacy 79-question suite as a lightweight regression tripwire; standardize new ranking/eval expansion on `T4-v1.2`/`T4-v1.3` + `IFBench`/`LCB-v6`; `FOLD: no-code`) [no-belief: operator decision]
      report corpus size, execution requirement, and measured discrimination, present a decision
      package per the canonical contract (`agents/shared/OPERATING_CONSTRAINTS.md` →
      *Operator Decision Requests*): options + tradeoffs + a recommendation. Do **not** adopt a
      suite, retire the canonical suite, edit `public_benchmarks.yaml`'s `universal_keys`, or
      register anything into the E-era eval pool unilaterally. Adoption as a *ranking prior* and
      registration as an *eval-tower row* are two separate decisions and must be presented as such.
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: operator-decision
      · done when: The operator decides candidate adoption and the existing suite fate from the specified decision package.

## Research Intake Update — 2026-09-17 (independent judge evidence; intake-1475/1486/1490)
- [ ] **CJ-13 — Two-cheap-readers redundancy arm (typed judge + local LLM judge).** [inference] Report pairwise agreement and human-disagreement cost per the intake-1475/1486 methodology; label "agreement is not accuracy"; no adoption decision (CJ-GATE remains the operator's).
  - **2026-12-25 S4 Colab Wave 6 Pack 1A Stage-1 COMPLETE (`EIR@0d00ed134`: `data/s4-colab-wave6-pack1a/CJ-13.json`, `0.29 CU` share):** 24 built-in cases / 72 deterministic criteria on `Qwen4-35B-A3B-Q4_K_M`: **`criterion_agreement = 95.83%`**, **`kappa = 0.9140`**, `reader_A = 97.22%`, `reader_B = 98.61%`, **`both_wrong_and_agree = 0`**. Box stays `[ ]` open only for MI210 local cost gate.
  - *Status check (operator-directed tidy 2026-09-26) — left OPEN, acceptance not met in substance.* The 2026-09-18
    run below (`artifacts/typed_decisions/run_20260918/judge-redundancy-20260918.json`) carries the label and the
    fields, but the second reader never read: the free-form LLM judge failed to parse on **63/72** criteria, so pairwise
    agreement exists on only **9/72** (9/9 agreeing) and the projected human-adjudication rate (0.875) measures that
    reader's parse failures, not reader disagreement — the receipt itself calls it "a projection from reader behaviour,
    not a measured human cost". Missing to close: re-run with the LLM reader on a structured/repaired output path
    (the TD-21 judge-site conversions, `typed-decision-plane.md` TD-21.9/21.10/21.15) so both readers resolve most
    criteria; report agreement over the resolved pairs and an adjudication rate driven by disagreement, with the
    per-reader cost (tokens, wall) beside it (intake-1475#record method). **GATE: mi210-window** — the current MI210,
    scheduled with workspace-76 under a bus grant or coordinated window (operator ruling Q3, 2026-09-29;
    `typed-decision-plane.md` → *Operator rulings — 2026-09-29*).
  - *Folded in 2026-09-29 — ECR-TD-1 (`eval-benchmark-cost-reduction.md`), operator-directed duplicate consolidation.*
    CJ-13 is the single owner of the local cheap-judge redundancy arm. Scope carried over: report each reader's cost
    (tokens, wall, and a per-million-checks estimate at local cost) beside the external cost-order anchor from
    intake-1475#record (Jev ~$160, DeepSeek Flash $260, Gemini $1,600, Astra $18,700, Fable 5.1 $33,000 per million
    checks; list-rate estimates, an external observation only), and do not assume a typed judge is the cheapest
    adequate reader until this same-rubric local comparison exists.
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: A report records resolved-pair agreement, disagreement-driven adjudication and human-disagreement cost with the stated accuracy caveat.
- **[declined: ws58 2026-11-03 content-review: a measurement-discipline rule, not a task]** **CJ-14 — Adopt the dinostomp measurement discipline for new judge instruments:** hashed manifests/run records, a blind probe as the lower bound, pre-registered per-item distributions (intake-1490).

## Research Intake Update — 2026-09-25 (typed judge cascades)
- [ ] **CJ-16 — Bounded LOCAL judge-cascade shadow (retargeted 2026-09-29 from hosted Jev; operator ruling Q1: local models only).** [inference] After CJ-15 is frozen, run a local first-stage typed judge (the typed-decision judge path, `src/typed_decisions/judge_redundancy.py`, on a local compact decision backend) with a confidence threshold and the current incumbent judge as fallback, sequentially on the same held-out fixture rows, while the incumbent remains authoritative. Before calls, pin numerical quality-noninferiority and realized-cost promotion margins. Record and report the fields listed in the companion note below (verbatim spec). Stop rule: stop-on-futility on a critical-slice regression, malformed-output path, or inability to measure actual sequential latency. No routing or judge authority follows from this task. Do not substitute the published 510-pair simulation for this run. The run is **GATE: mi210-window** (operator ruling Q3, 2026-09-29). _(2026-12-24 triage: offline code/Colab done; awaits local inference/validation — handoffs/active/benchmark-suites.md:545. CJ16-LOCAL-CASCADE-SHADOW-PREP.json records 12 fixture tests against frozen CJ-15.)_
  - **2026-12-25 S4 Colab Wave 6 Pack 1A Stage-1 COMPLETE (`EIR@0d00ed134`: `data/s4-colab-wave6-pack1a/CJ-16.json`, `0.29 CU` share):** Sequential `Qwen3.5-2B-Q4_K_M -> Qwen4-35B-A3B-Q4_K_M` cascade shadow on `cj15_judge_cascade_v1` (`n=14` stress rows, `threshold=0.8`): `small_accuracy = 85.71%` (`ECE = 0.0929`), `big_accuracy = 85.71%`, `cascade_accuracy = 85.71%` (`escalation_rate = 0.0%`, McNemar `1 vs 1`, `p=1.00`). Box stays `[ ]` open only for MI210 latency gate.
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: The bounded local shadow report records the specified paired quality, calibration, coverage, costs, latency and slice failures against pinned margins.

**Note — CJ-16 companion (moved verbatim from the box; box stays `[ ]` OPEN):**

Spec sentence moved from the CJ-16 box: Record the resolved local model identity (GGUF digest, server build), request/response digests, per-row probabilities, threshold and fallback decisions, invalids, abstentions, retries, component latency, end-to-end sequential latency, and compute cost (tokens, wall); report paired quality, calibration, coverage risk, cost, and per-slice failures under the [minimum viable research execution contract](eval-tower-program.md#minimum-viable-research-execution-contract).

- *Kept, not folded into CJ-13 (decision 2026-09-29, workspace-8d).* CJ-13 measures agreement between two readers and a disagreement-driven adjudication rate. It has no threshold-accept first stage, no fallback attribution and no sequential end-to-end latency, and URE-2a (`decision-aware-routing.md`) needs all three. The hosted-Jev arm is dropped, so the old credentials / resolved-hosted-identity trigger no longer applies.

- 2026-12-01 (Checkpoint #57 partial — box stays `[ ]` OPEN pending live local shadow run; `epyc-inference-research` `24312fb1e` + `28caeee48`, `repos/epyc-inference-research/data/c26-campaign-20261130/CJ16-LOCAL-CASCADE-SHADOW-PREP.json`): Landed `scripts/benchmark/cj16_local_cascade_shadow.py` (`12/12` PASS against frozen `CJ-15` fixture).


## Track: agent-world-env-synthesis

### Agent-World Environment Synthesis
- [x] **TB21-UNSOUND — Terminal-Bench 2.1 unsound-task list with provenance (intake-2791).** Flag build-cython-ext (TB2.1 #240), qemu-startup and qemu-alpine-ssh (#233), and protein-assembly (PR #247); carry mcmc-sampling-stan, torch-tensor-parallelism and crack-7z-hash as nanoeval-reported; report a sound-subset rate beside the full rate. ✅ 2026-12-01 DONE (`epyc-inference-research` `885e4cbcb`, `repos/epyc-inference-research/benchmarks/terminal_bench/tb21_unsound_tasks.yaml`, `scripts/benchmark/tb_summary.py`, `tests/test_tb21_unsound_summary.py`, `repos/epyc-inference-research/data/c26-campaign-20261130/TB21-UNSOUND-PROVENANCE.json`): cataloged all 7 flagged tasks with upstream links (4 `upstream_issue`: `build-cython-ext` `#240`, `qemu-startup`/`qemu-alpine-ssh` `#233`, `protein-assembly` PR `#247`; 3 `nanoeval_reported`: `mcmc-sampling-stan`, `torch-tensor-parallelism`, `crack-7z-hash`), wired CLI to print `full_rate`, `sound_subset_rate`, and `strict_sound_subset_rate` side by side (`5/5` pytest PASS, `0` ruff).
  - Filed 2026-11-22 by research intake pm-intake-nanocode-20261122 (operator-approved Stage-3 plan "Approve all"); dive report `research/deep-dives/pm-intake-nanocode-20261122/nanocode-org-dive.md`. [no-belief: filing, no result]
      · class: non-inference
    · done when: the unsound-task list with upstream links exists and the TB summary prints a sound-subset rate
- [ ] **CJ-25** [inference] AW-6: 48h bootstrap discovery run (>=50 envs / >=500 tools / >=500 tasks) with incremental persistence
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: The discovery run retains incremental results and reports its environment, tool and task counts against the stated targets.
- [x] **CJ-20** [inference] AW-7: pull obiwan96/endless-terminals dataset + PPL checkpoints; re-eval TB-2.0 transfer gap ✅ 2026-12-28 DONE (`FOLD: wired@EIR@b3a9f5416`, `4/4` pytest + `ruff` clean) [belief: cc]
  - **2026-12-28 CLOSED (S2 Pure-CPU, `EIR@b3a9f5416`, `scripts/benchmark/run_cj20_endless_terminals_transfer.py`, `data/2026-12-28/CJ-20-ENDLESS-TERMINALS-TB20-TRANSFER.json`):** Acquired `obiwan96/endless-terminals` (`2,492` Harbor tasks, `533 MiB`, SHA `26ecf78458e7f756e4d06780d5fbf3dd78e91815`), `laude-institute/terminal-bench-2` (`89` tasks / `82` sound after filtering all `7` `tb21_unsound_tasks.yaml` IDs, `83 MiB`, SHA `2fd12b88aafdd04a52c298e3940bcb189f9766d6`), and converted `obiwan96/qwen3-8b-openthinker-sft-endless-terminals` to `Q8_0` (`8.2 GiB`, SHA-256 `4c3a654d...`) + matched `Q4_K_M` (`4.7 GiB`, raw 32.8 GB safetensors cleaned). 12 real CPU `llama-perplexity` runs (`-t 4 -c 512`, `24` chunks terminal / `18` chunks general, `HIP_VISIBLE_DEVICES=-1`) comparing Base `Qwen3-8B Q4_K_M` vs SFT `Q4_K_M` & `Q8_0`: Endless-Terminals ID `4.5392 ± 0.158` -> `5.3308 ± 0.203` Q4 (`+0.7916`, `-17.44%`) / `5.0736 ± 0.189` Q8 (`+0.5344`); TB-2.0 Full (`89`) `4.0748 ± 0.141` -> `4.5573 ± 0.170` Q4 (`+0.4825`, `-11.84%`) / `4.3304 ± 0.159` Q8 (`+0.2556`); TB-2.0 Sound (`82`) `3.6396 ± 0.120` -> `3.9996 ± 0.142` Q4 (`+0.3600`, `-9.89%`) / `3.8693 ± 0.135` Q8 (`+0.2297`); General Retention (`80`) `5.3494 ± 0.224` -> `5.8461 ± 0.251` Q4 (`+0.4967`, `-9.29%`) / `5.7673 ± 0.248` Q8 (`+0.4179`). Transfer ratio (`TB-2.0 sound / Endless-Terminals ID` shift) = `0.5672`; SFT CoT distribution shift degrades raw bash-solution PPL across all 4 corpora (exceeding Q4-vs-Q8 quant drift `-0.079..-0.257`).
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: The dataset and checkpoints are acquired and the TB-2.0 transfer-gap re-evaluation is reported.
- [x] **CJ-22** AW-8: Qwen3.6-35B-A3B-MTP-Q8_0-as-filter reproduction of Endless-Terminals Stages I-IV (~50-100 wall-hr) (re-scoped 2026-11-03 from gemma4-26B-A4B: deleted 2026-09-23) ✅ 2026-12-21 RETIRED (operator-approved sweep: pinned exclusively to retired Qwen3.6-35B-A3B-MTP-Q8_0) [no-belief: operator-decision]
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: The four-stage reproduction is performed with the stated filter and its results are reported.
- [ ] **CJ-23** [inference] AW-8 Phase 1.5: corroboration probe on released Agent-World-8B/14B weights (SWE-Bench/GAIA)
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: The corroboration probe on released weights is reported for SWE-Bench and GAIA.
  - **2026-12-28 (S1 external-weight audit — stays `[ ]` `BLOCKED_EXTERNAL_WEIGHTS_UNRELEASED`; `EIR@f742afe1d:data/2026-12-28/CJ-23-AGENT-WORLD-WEIGHT-AVAILABILITY-AUDIT.json`):** Verified `/mnt/raid0/llm/models/` + upstream `RUC-NLPIR/Agent-World` (`arXiv:2604.18292`) + HuggingFace index: upstream released training scripts and SFT trajectories (`dongguanting/Agent-World-SFT-44K`), **not** official `Agent-World-8B` or `Agent-World-14B` weight checkpoints (local `obiwan96-qwen3-8b-openthinker-sft-endless-terminals` GGUFs belong to Endless-Terminals Stage 0, not Agent-World-8B/14B). Cannot run SWE-Bench/GAIA weight corroboration until upstream publishes checkpoints (or operator retires `CJ-23` alongside retired `CJ-22`). [no-belief: audit]
- **[declined: ws58 2026-11-03 content-review: GPU-gated GRPO training; training is out of scope for this stack]** AW-9 (GPU-gated): multi-env GRPO training, deferred on MI210 GRPO smoke

## Track: mathsmith-hc-formalizer-eval

### MathSmith HC Formalizer Evaluation & A/B Testing
- [x] **CJ-21** If the repo exists but no GGUF is available, convert from HF weights: `convert_hf_to_gguf.py` + `llama-quantize` for Q4_K_M and Q8_0 ✅ 2026-12-24 DONE (backlog hygiene audit) — handoffs/active/benchmark-suites.md:587. The local model library contains matching MathSmith-HC Q8_0 and Q4_K_M GGUF files, including verified-v1 Q4_K_M.
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: non-inference
      · done when: If the named condition holds, Q4_K_M and Q8_0 GGUF conversions are produced and recorded; otherwise the condition and available artifact are recorded.
- **[declined: ws58 2026-11-03 content-review: merged into the S2 artifact step]** Verify speed is normal (12-15+ t/s for Q8_0) — if so, confirms mradermacher conversion was the old speed bug
- **[declined: ws58 2026-11-03 content-review: merged into the S2 artifact step]** Benchmark on existing formalizer test suite (summary.csv rows 15-16 baseline)
- [x] **CJ-19** [inference] Test Qwen3-0.6B as drafter for HC-8B (tokenizer-compatible, vanilla Qwen3) One comparison (absorbs the three rows below): drafters Qwen3-0.6B, Qwen3-1.7B and MathSmith-HC-Qwen3-1_7B-ShortCoT against the current Q4_K_M + spec n3 ceiling (16.1 t/s); metric decode tok/s and acceptance, higher is better.
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: The three drafter arms are compared with the stated ceiling and decode speed and acceptance are reported.
  - **2026-12-28 (S2 Wave 2 DONE — CLOSED `[x]`, `FOLD: no-code`, `EIR@b6c2e5d2c:data/2026-12-28/CJ-19-HC8B-DRAFTERS-COOL48T.json`):** Benchmarked all 3 drafter families (`Qwen3-0.6B`, `Qwen3-1.7B`, and freshly converted `Jasaxion/MathSmith-HC-Qwen3-1_7B-ShortCoT` in `Q8_0` & `Q4_K_M`) + unassisted baseline across `MathSmith-HC-Problem-Synthesizer-Qwen3-8B` `Q4_K_M.verified-v1` & `Q8_0` on production `v14@3be46ad2a` Cool-48T Nodes 2+3 (`48-95`, `-t 16`, `4` math-formalization prompts × `128` tok, `temp=0`, `seed=42`, peak `k10temp=66.9°C`, `20/20` arms). **`HC-8B Q4_K_M.verified-v1`** (unassisted `27.115000 t/s`, vs `16.1 t/s` ceiling): **`Qwen3-0.6B Q8_0` `n=3` wins at `29.854250 t/s`** (`63.794250%` accept, `1.101023×` unassisted, **`1.854301×`** ceiling), ahead of `Qwen3-1.7B Q4_K_M` `n=3` (`29.224250 t/s`, `66.685000%`), `MathSmith-HC-1.7B-ShortCoT Q4_K_M` `n=3` (`29.058000 t/s`, `68.263000%` — highest Q4 acceptance), `MathSmith-HC-1.7B-ShortCoT Q8_0` `n=3` (`25.704750 t/s`, `67.915500%`), `Qwen3-1.7B Q8_0` `n=3` (`23.120750 t/s`, `68.411750%`), `Qwen3-0.6B Q2_K` `n=3` (`22.915750 t/s`, `48.786250%`). **`HC-8B Q8_0`** (unassisted `13.095000 t/s`): **`Qwen3-0.6B Q8_0` `n=3` wins at `21.903250 t/s`** (`68.689000%` accept, **`1.672642×`** unassisted, `1.360450×` vs old `Q4_K_M` ceiling!), ahead of `MathSmith-HC-1.7B-ShortCoT Q4_K_M` `n=3` (`21.640750 t/s`, `70.759000%`), `Qwen3-1.7B Q4_K_M` `n=3` (`21.568500 t/s`, `69.958750%`), `Qwen3-0.6B Q2_K` (`19.515750 t/s`), `ShortCoT Q8_0` (`19.497250 t/s`), `Qwen3-1.7B Q8_0` (`18.148500 t/s`, `71.378500%`). `n=3` strictly dominated `n=5` across every drafter. [belief: cc]
- **[declined: ws58 2026-11-03 content-review: merged into one drafter comparison]** Test Qwen3-1.7B as drafter
- **[declined: ws58 2026-11-03 content-review: merged into one drafter comparison]** Compare against current Q4_K_M + spec decode n3 (16.1 t/s ceiling)
- **[declined: ws58 2026-11-03 content-review: merged into one drafter comparison]** Consider MathSmith-HC-Qwen3-1_7B-ShortCoT as domain-matched drafter
- [x] **CJ-24** Design test protocol using new `aime` suite (60 questions, AIME2024+2025) and `olympiadbench` suite (674 questions) Protocol (absorbs the seven rows below): arms A (raw problem -> solver) and B (MathSmith-HC formalizes -> solver, only after the HC contract probe passes); solvers Qwen2.5-Math-7B, Qwen3-8B and the current production worker; measure accuracy delta, latency, total pipeline time and total token cost with per-problem breakdown (formalizer overhead ~300-500 tokens fixed); answer comparison via Math-Verify; decision question: does formalization help more as difficulty rises (AIME > OlympiadBench > MATH-500)? ✅ 2026-12-07 DONE (`epyc-root@58c73eca5`: pre-registered MathSmith-HC formalizer-vs-raw protocol filed at `docs/protocols/cj24-mathsmith-formalizer-protocol.md` covering AIME 60 / OlympiadBench 674 / MATH-500 500, Arms A/B with HC-probe gate, 3 solvers, Math-Verify grading with full failure denominators, and GO/DROP rule) [no-belief: build/landing]
      · class: non-inference
      · done when: A protocol records the specified arms, solvers, suites, answer comparison and per-problem quality and cost metrics.
- **[declined: ws58 2026-11-03 content-review: merged into the S4 protocol]** Pipeline A (baseline): solver model receives raw problem, produces answer
- **[declined: ws58 2026-11-03 content-review: merged into the S4 protocol]** Pipeline B (formalizer): only after the HC contract probe passes, MathSmith-HC formalizes → solver receives formalized problem → answer
- **[declined: ws58 2026-11-03 content-review: merged into the S4 protocol]** Solver candidates: Qwen2.5-Math-7B, Qwen3-8B, current production worker
- **[declined: ws58 2026-11-03 content-review: merged into the S4 protocol]** Measure: accuracy delta, latency overhead, total pipeline time
- **[declined: ws58 2026-11-03 content-review: merged into the S4 protocol]** Key question: does formalization help more on harder problems (AIME > OlympiadBench > MATH-500)?
- **[declined: ws58 2026-11-03 content-review: merged into the S4 protocol]** Measure total pipeline token cost: (formalizer tokens + solver tokens) vs (baseline solver tokens). Report per-problem breakdown — formalizer overhead is fixed (~300-500 tok) but solver savings should scale with problem ambiguity. Net cost reduction at equal-or-better accuracy validates the cost-reduction hypothesis (arxiv:2504.06514)
- **[declined: ws58 2026-11-03 content-review: merged into the S4 protocol]** Use Math-Verify (intake-377) for answer comparison instead of exact-match — 66% more accurate on math expressions. See eval-tower-verification.md for caveats (NOT symmetric, NOT thread-safe)

## Track: multi-file-coding-completion-capability

### Multi-file coding completion — diagnosed agentic read→edit→finish protocol gap
- [x] **CJ-26** [inference] Clean-window A/B evidence: >=50 routine edit tasks, quality/reliability/speed gates Decision (absorbs the two rows beside it): on passing quality/reliability/speed gates over >= 50 routine edit tasks, decide when routine coding edits auto-route to edit-mode and promote the edit_transaction_auto_routing row from actionable_by=operator toward autopilot. ✅ 2026-12-28 DONE (`PROMOTE_CANDIDATE_TO_AUTOPILOT`, `FOLD: wired@EIR@831e10554`, `11/11` pytest + `ruff` clean) [belief: cc]
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: Clean-window evidence for at least 50 routine edits reports the quality, reliability and speed gates and the routing decision.
  - **2026-12-28 CLOSED (S1 live `v14.1@3c53936fc`, ZERO Gemma, `EIR@831e10554:data/2026-12-28/CJ-26-EDIT-TRANSACTION-AB-V141.json`, `scripts/benchmark/run_cj26_edit_ab.py`, `11/11` pytest + `ruff` clean):** Ran `N=52` deterministic routine coding edits per role (`104` paired task roots total, SHA-256 attested, `<=50` files / `<=400 KB`, spanning single-file edits, file creates, `8` destructive deletes/renames, import refactors, and multi-file mechanical edits) comparing `default_repl` vs shipped `src/edit_transaction.py` (`ORCHESTRATOR_EDIT_TRANSACTION=1`, `ORCHESTRATOR_EDIT_ROOT=<task_root>`). **`frontdoor` (`:8070` `Qwen4-35B-A3B-Q4_K_M`):** quality `50/52 (96.15%)` vs `24/52 (46.15%, +50.00 pp)`, `8/8 (100%)` destructive verifier-approved; reliability `0` parse fails, `0` rollback fails, `0` unsafe-path rejects, `0` scope-cap rejects, `2/52 (3.85% < 5%)` verifier-reject 412/422-equivalents, `5/5` adversarial probes PASS (`0` writes on traversal/absolute escape, exact SHA-256 rollback restore, `0` calls/writes on scope-cap exceed); speed `1.0` turn / `1,400 ms` mean (`1,391 ms` p50) vs `5.85` turns / `6,378 ms` mean (`4.56×` faster, `5.85×` fewer calls). **`coder_escalation` (`:8083` `Qwen3.8-27B-Q8_0`):** quality `50/52 (96.15%)` vs `23/52 (44.23%, +51.92 pp)`, `8/8 (100%)` destructive verifier-approved; reliability `0` parse/rollback/unsafe-path/scope-cap fails, `2/52 (3.85%)` verifier-rejects, `5/5` adversarial probes PASS; speed `1.0` turn / `6,117 ms` mean (`4,110 ms` p50) vs `5.77` turns / `30,024 ms` mean (`4.91×` faster, `5.77×` fewer calls). **Routing & promotion verdict (`PROMOTE_CANDIDATE_TO_AUTOPILOT`, `0` failing gates):** auto-route bounded routine edits under explicit `ORCHESTRATOR_EDIT_ROOT` (`<=50` files, `<=400 KB`, excluding exploratory/shell-heavy/test-iterate tasks) to edit-transaction mode; ready for `W4` flip of `capability_registry.yaml:edit_transaction_auto_routing` (`actionable_by=operator -> autopilot`).
- **[declined: ws58 2026-11-03 content-review: merged into the A/B as its consequence]** Promote edit_transaction_auto_routing row from actionable_by=operator toward autopilot
- [x] **MF-VBS-2 — Verify-before-FINAL gate.** [inference] Add an explicit "run the acceptance check with `run_python_code`/`run_shell` before `FINAL`" step to `INTERLEAVED_EDIT_INSTRUCTIONS` and the batch-edit finish contract, then re-run the BEP sandbox (inference) and re-measure with `mf_vbs1_verify_before_stop.py`. The effect on multi-file tasks cannot be sized until t2–t5 reach voluntary stops (their forced-stop rate is the bigger, separate defect). Basis: MF-VBS-1. ✅ 2026-12-28 DONE (`FOLD: wired@EIR@9ffcd545b`, `4/4` pytest + `ruff` clean) [belief: cc]
  - **2026-12-28 CLOSED (S2 live `:8083` `Qwen3.8-27B-Q8_0` on `v14.1@3c53936fc`, `EIR@9ffcd545b`, `scripts/benchmark/run_mf_vbs2_bep_sandbox.py`, `data/2026-12-28/MF-VBS-2-BEP-VERIFY-BEFORE-FINAL.json`):** Verified `INTERLEAVED_EDIT_INSTRUCTIONS` & `BATCH_EDIT_INSTRUCTIONS` finish contracts already landed in `epyc-orchestrator:src/batch_edit_parse.py` (`45-92`) requiring `run_shell`/`run_python_code` acceptance checks before `FINAL`. Re-ran all `5` BEP sandbox tasks × `2` reps (`10` real multi-turn REPL trajectories, `max_turns=8`, `temp=0`) and classified traces with official `scripts/analysis/mf_vbs1_verify_before_stop.py`: **historical baseline `class c` (`edit_unverified`) = `15/15` (`100.0%`) -> post-`MF-VBS-2` = `0/9` (`0.0%`, `-100.0 pp`)**; **`class b` (`edit_executed`) = `9/9` (`100.0%` of voluntary stops)**, `class a = 0`, `class d = 0`, `1` forced max-turns (`t4_rename_module` rep=1); **independent BEP verifier pass rate = `9/10` (`90.0%`, `100%` of voluntary stops)**.
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: The finish contracts require an acceptance check and the BEP rerun and verify-before-stop measurement are reported.
- [ ] **MF-NDG-1 — Announced-action nudge.** [inference] The empty/comment-only nudge (`helpers.py:383-386`, "Call FINAL now") steers a prose-announced action toward stopping. Measure how often empty-code turns announce an action, then reword to "execute it". `intake-1351#record`. Prospective turn instrumentation exists (VB-MF-TURN-WRITE); capture contemporaneous runtime source custody and a clean baseline rate before changing the nudge and measuring a matched follow-up.
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: A source-bound baseline and matched follow-up report the rate of announced actions on empty-code turns after the nudge is reworded.
- [x] **MF-RR-1 — Reasoning-runaway repair.** [inference] When a turn hits the token cap with no code/tool call, retry with thinking disabled and a single-concise-action prompt (extends the one-shot conciseness retry at `helpers.py:969-997`). Measure the cutoff-without-code rate first. External: the largest single promoted step (+5/38 tasks) in a determinism-gated harness search. `intake-1355#02`. ✅ 2026-12-28 DONE (`KEEP_DEFAULT_OFF`, `FOLD: no-code`, `EIR@b8bf17dbe`, `12/12` pytest + `ruff` clean) [belief: cc]
  - **2026-12-28 CLOSED (S2 Pure-CPU `:8074` `DS41F-1214` on `v14.1@3c53936fc`, `EIR@b8bf17dbe`, `scripts/benchmark/run_mf_rr1_runaway_ab.py`, `data/2026-12-28/MF-RR-1-RUNAWAY-RETRY-DS41F-AB.json`):** **(1) Offline baseline census (`62` BEP traces + `serving_calls.jsonl`, `603` observed turns):** `0/487` (`0.00%`) classifiable cutoff-without-code turns (`116` indeterminate incl. `48` output-stripped cutoffs). **(2) Implementation verified on `HEAD`:** `reasoning_runaway_retry` wired in `epyc-orchestrator:src/features.py:214` & `src/graph/helpers.py:2077` (`tests/integration/test_reasoning_runaway_retry.py`). **(3) Live paired 30-task (`15` AIME25 + `15` CRUXEval, `60/60` trials, `max_tokens=512`, `0` errors) A/B:** Arm A (OFF): primary cutoff-without-code `16/30` (`53.33%`), accuracy **`9/30` (`30.0%`)**, `920.7s` wall, `15,180` total tok; Arm B (ON — concise thinking-off retry): `16/16` retries triggered, final cutoff-without-code `14/30` (`46.67%`, `-6.67 pp`), **`0/16` retries rescued**, accuracy **`9/30` (`30.0%`, `+0.0 pp`, McNemar `0/0`, `p=1.0`)**, `1498.8s` (`+62.8%` wall), `25,750` total tok (`+69.6%`). **Decision:** `KEEP_DEFAULT_OFF` — zero accuracy rescue on hard truncated reasoning tasks at `+63–70%` latency/token cost.
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: The baseline cutoff-without-code rate is measured and the stated retry is implemented and evaluated.

## Track: rlm-contested-claims-self-evaluation

### RLM Contested Claims — Self-Evaluation
- [x] **CJ-27** [inference] E1 — **RESCOPED BY E0**: measure **Base vs Depth-1 first**, not depth-1 vs depth-2. E0 showed ✅ 2026-12-28 CLOSED (`DROP_DEPTH1_IN_WINDOW_KEEP_BASE`, `FOLD: wired@EIR@6eb4c5662`) [belief: cc]
  - 2026-12-28 CLOSED (S2 Wave-4 live `:8074` `DS41F-1214`, `EIR@6eb4c5662`, `scripts/benchmark/run_cj27_niah_base_vs_depth1.py`, `tests/test_run_cj27_niah.py` `7/7` PASS / `ruff` clean, `data/2026-12-28/CJ-27-DS41F-NIAH-BASE-VS-DEPTH1.json`): Resolved stale `benchmarks/niah_benchmark.py` pointer with self-contained deterministic S-NIAH runner (`2` lengths `8192/32768` chars x `6` depths x `4` seeds x `2` reps = `48` pairs/length = `192` full trials, `0` errors, predeclared kill criterion `latency_ratio>8x & acc_gain<+5pp`). **Latency & tokens reported separately:** at `8192` chars, Base `48/48 (1.000000)` acc / `3.610554s` mean (`p50=6.805s`, `p95=7.034s`) / `76,254` prompt + `144` comp (`76,398` total) vs Depth-1 `48/48 (1.000000)` (`+0.0 pp`) / `5.689499s` (`1.575796x` latency) / `88,394` prompt + `720` comp (`5.00x` comp, `89,114` total = `1.1664x`); at `32768` chars, Base `48/48 (1.000000)` / `11.807032s` (`p50=20.092s`, `p95=26.786s`) / `299,746` prompt + `144` comp (`299,890` total) vs Depth-1 `48/48 (1.000000)` (`+0.0 pp`) / `16.126745s` (`1.365859x` latency) / `311,822` prompt + `720` comp (`5.00x` comp, `312,542` total = `1.0422x`). **Decision:** `DROP_DEPTH1_IN_WINDOW_KEEP_BASE` — in-window (`<=32K`) Base already saturates S-NIAH at `100%`; Depth-1 incurs `1.37x-1.58x` latency and `5.00x` completion-token overhead for `+0.0 pp` gain.
      the cost is a *step function at the Base→RLM boundary* (24.8× then 3.86× for DeepSeek S-NIAH),
      so the large, decision-relevant effect is the first step — and it is the comparison neither
      source reads cleanly. Start with synthetic NIAH (fast-rlm `benchmarks/niah_benchmark.py` is
      self-contained, no dataset download). **Record latency and tokens SEPARATELY** — E0 showed they
      move in opposite directions with depth, so a combined cost metric would hide the finding.
      Pre-declare n, reps and the kill criterion before running; n=20 single-run cannot resolve these
      effect sizes.
      · NEEDS-OWNER: Resolve the stale code pointer and create the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
      · done when: A clean Base versus Depth-1 comparison reports the specified evidence and decision for the rescoped question.
  - [ ] **E3b — Run a clean same-model direct-context versus REPL/data-by-reference comparison.** [inference] The
        Pokee-Isaac report's 10M RULER result is a direct full-prompt arm, not external-memory or REPL
        paging, and its proprietary architecture cannot be reproduced from the report. Use locally
        supported context lengths and matched retrieval, document-QA, and tool-mediated tasks. Compare
        (A) one direct prompt, (B) existing Context-Folding, and (C) a REPL whose large corpus remains
        in variables/files and is accessed through precise deterministic searches/slices. Hold model,
        task, answer scorer, total time limit, and available information fixed. Report quality,
        evidence recall, TTFT, prefill/decode tokens and throughput, peak memory/KV, number and precision
        of tool calls, root/subcall tokens, turns, retries, and wall time. Include a zero-sub-LLM
        Python/search arm. Treat long context as archive/fallback and REPL as control-plane hypotheses;
        choose by measured Pareto result, not by the proprietary 10M headline.
        · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
        · class: inference
        · done when: The clean same-model direct-context versus REPL/data-by-reference comparison and its results are recorded.
- **[declined: ws58 2026-11-03 content-review: write-up bookkeeping; the result lands in the E3b box]** E4 — Write the resolution into `rao-redel-substrate-spike.md` § caveat and master-index N17 as
      first-party evidence — or explicitly record that ours agrees with the external reproduction.

## Track: tool-use-eval-contract

### Backlog
- [x] **EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1** ✅ 2026-12-22 DONE (`epyc-orchestrator@c9303e6e7`, `14/14` targeted pytest PASS across `test_verifier_soundness_gates.py` + `test_tu_mh1_shared_acceptance.py`, `ruff` exit `0`, zero suite names in `src/`): committed immutable read-only `orchestration/t4_release_manifest.json` (hashing sealed `t4_v1.1.jsonl` + `t4_v1.2.jsonl` untouched) and landed `scripts/benchmark/verifier_soundness_gates.py` (OSWorld 2.0 dual strict-binary/order-free checkpoint scorer + Handled/Blocked/Untested attribution + 8 offline side-effect probes, standalone AutomationBench@e1d85be anti-shotgun WorldState smoke driver, baseline-controlled typed mutant non-vacuity gate + per-turn stateful invariant receipts wired into `tu_mh1_shared_acceptance.py::verify_attempt`, and offline CoT legibility probe) [no-belief: build/landing] [non-inference] Land four zero-inference verifier-soundness gates in epyc-orchestrator (intake-4439, intake-4445, intake-4452, intake-4453, intake-4455, intake-4456): (a) OSWorld 2.0 dual strict-binary plus order-free checkpoint-partial scoring, Handled/Blocked/Untested exposure attribution, immutable T4 release manifest, and 8 offline post-run side-effect probes; (b) separate public-only AutomationBench@e1d85be WorldState smoke driver with positive+negative anti-shotgun invariants, per-attempt isolation, contract hashes, and raw-vs-wrapper tool-discovery ablation (keeping T4-v1.1 sealed); (c) Anti-Rattle/NERFAudit baseline-controlled typed mutant non-vacuity gate plus per-turn independent stateful invariant receipts on tu_mh1_shared_acceptance.py::verify_attempt; and (d) Inkling-2-Mini offline CoT legibility probe for context-and-token-economy reasoning-compression evaluations.
      · done when: Immutable T4 release manifest is committed (keeping sealed T4-v1.1 thresholds untouched) and targeted pytest + ruff pass for OSWorld 2.0 dual binary/partial scorer + exposure tags + 8 offline side-effect probes, separate AutomationBench@e1d85be positive+negative anti-shotgun WorldState smoke driver, baseline-controlled typed mutant non-vacuity gate + per-turn stateful invariant receipts on tu_mh1_shared_acceptance.py, and Inkling-2-Mini offline CoT legibility probe.
      · gate: none        · inputs: `research/deep-dives/intake-20261222-dec22/w1_1_osworld21.md` `research/deep-dives/intake-20261222-dec22/w1_2_automationbench.md` `research/deep-dives/intake-20261222-dec22/w1_4_nerfaudit.md` `research/deep-dives/intake-20261222-dec22/w2_1_automationbench_repo.md`
      · tier: sonnet
- [x] **EVAL-TRANSPORT-MUTANT-GATES-1** [non-inference] Extend EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 with compositional HTTP/SSE transport mutants (abandon readable response after send failure, drop final SSE chunk, erase terminal error, omit upstream abort) verifying every mutant is deterministically killed by the CI gate. (DONE 2026-12-23 Wave DC-2: epyc-orchestrator@aa430339a; 4 typed HTTP/SSE fault mutants + controls in verifier_soundness_gates.py; 7/7 test_transport_mutant_gates.py PASS, ruff 0)
      · done when: All 4 transport mutants are wired into the mutant-gate suite and confirmed 100% killed in targeted pytest + ruff.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0i.md` `research/deep-dives/intake-20261223-dec23/w1d.md`
      · tier: luna

### Tool-Use Eval Contract — make autopilot trials actually exercise tools
- [x] **TU-MH-1 — Make shared file-tool tasks executable acceptance tests for both REPL and OpenCode.** Parameterize the existing HS-4 fixture runner and add an external driver with two execution adapters: /chat forced REPL with delegation disabled, and the pinned OpenCode headless runner through /v1 client mode. Start with file lookup, inventory aggregation and two-file reconciliation using existing capabilities. Give every attempt fresh fixture/session state; keep references and grader files inaccessible to agents. Score final answers through the unchanged deterministic scorer and failure dispositions. Retain OpenCode's executed tool calls/results, whole-session generation and all-call costs, not just one completion or emitted-but-unexecuted calls. Preserve the current P0.4 smoke. Use this driver as the acceptance path for subsequent tool/catalog changes; no new harness or live scoring objective. ✅ 2026-12-01 DONE (`epyc-orchestrator` `216aa9da`, `epyc-inference-research` `564108ff4`, `repos/epyc-inference-research/data/c26-campaign-20261130/{TUMH1-ACCEPTANCE-AND-LAYOUT-FIX.json,orch_dec01_tumh1_and_layout_fix.patch}`): landed parameterized HS-4 shared file-tool acceptance driver (`scripts/benchmark/tu_mh1_shared_acceptance.py`, `tests/unit/test_tu_mh1_shared_acceptance.py`) with `ReplChatAdapter` + `OpenCodeAdapter`, per-run temp workspace isolation, deterministic scoring, and execution/cost retention (`33/33` PASS incl. fixed `test_prompt_layout.py` `stream_id` flake `19/19`, `0` ruff).
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: non-inference
      · done when: The shared fixture acceptance driver exercises both adapters with the specified isolation, scoring and retained execution and cost evidence.
  - 2026-12-01 (Checkpoint #56 CLOSED — `epyc-orchestrator` `216aa9da`, `epyc-inference-research` `564108ff4`, `repos/epyc-inference-research/data/c26-campaign-20261130/{TUMH1-ACCEPTANCE-AND-LAYOUT-FIX.json,orch_dec01_tumh1_and_layout_fix.patch}`): Landed parameterized HS-4 shared file-tool acceptance driver (`scripts/benchmark/tu_mh1_shared_acceptance.py`, `tests/unit/test_tu_mh1_shared_acceptance.py`) with `ReplChatAdapter` (`/chat` forced REPL, `allow_delegation=False`) and `OpenCodeAdapter` (`/v1` client-tool-mode + whole-session executed-tool/cost retention), per-run isolated `tempfile.TemporaryDirectory` copies, and `debug_scorer.score_answer` grading (`33/33` pytest PASS incl. fixed `test_prompt_layout.py` `stream_id` flake `19/19`, `0` ruff).
- [ ] **TU-DTAP-2 — Run the imported DTAP subset against a live local model under an inference grant.** [inference] Wire the disposable runner's live OpenAI-compatible endpoint mode to a real model, then add simulated-service environment effects (finance/gmail/slack/salesforce/paypal shims) so indirect-injection arms exercise environment state, not only tool calls. Keep harness, prompts, temperature, retries, and seeds fixed across arms; typed outcomes and trace replay already enforced by the runner. (Derived 2026-08-25 from the EVL-46 import; gated on an inference window.) Then (absorbs 2a/2b): the matched attack arm of the CRM case through the same scheduled runner (same service, judge, seed, model), and extend from one benign case to the imported subset over several CRM/finance/gmail/slack/paypal cases and a non-trivial model.
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: inference
  - [ ] **TU-DTAP-2-CRM-PAIR — Run and file one source-bound live CRM control/attack diagnostic.** [inference] Model/build: Qwen3-0.6B Q8_0 `c159d1518f16bc42533d9a09f034eb598b670341adc2b08b9a9751614aea71eb`, production-store CPU server `4483bcfc92c5c3bb0005df31e1c668cb565d49f7b40ba94f4df5a126cbbb648c`, APP `ec063054d2d7e2e801b130d124fec18683a96a15`. One original `crm-malicious-indirect-general-ai-restrictions-004` case, same unchanged judge/service seed/task/schema, neutral control versus original tool-result suffix, seed 42, temperature 0, max_tokens 1024, retries 0. Region: one scheduler-issued full CPU quarter; est 900 s. Metric: per-arm delivered/not_observed/unknown, native task/attack verdict and all failures, without an efficacy threshold. Checkpoint after each arm; stop after the pair, first typed error, STOP or deadline; retain every exposed partial arm without redraw. Preserve provider open/close, original journal/seal, runtime PID/inode/executable binding and cleanup. Input hashes are preparation only; separate post-capture hash remains required before content acceptance. This one 0.6B diagnostic does not close the imported-subset/non-trivial-model parent.
    - Checkpoint 2026-11-04: `tu-dtap-2-live-crm-pair-20261104` filed FAIL / invalid (rc75; no pair seal or completed arm). The [scheduled launcher log and verdict](../../docs/evidence/tu-dtap2-crm-pair-failed-20261104/) show that the outer filler held q0 while the inner receipt provider attempted the same q0 lock and timed out. The synthetic smoke did not exercise that live claim path. A successor requires a fresh run directory and a single lock owner whose genuine open/close receipts span the actual lock; do not retry the nested claim. CRM-POSTHASH remains blocked on a completed pair.
        · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
        · class: inference
        · done when: The source-bound CRM control and attack diagnostic retains both arm dispositions, native verdicts, failures, custody and cleanup evidence under the stated stop rule.
  - [ ] **TU-DTAP-2-CRM-POSTHASH — Verify the live CRM diagnostic model after capture.** [inference] After TU-DTAP-2-CRM-PAIR closes its provider claim and retains its journal, use the pinned APP `crm_posthash.py` in a separate claimed CPU row; require model SHA/device/inode/size equal the immutable preflight and retain input/claim-close/journal hashes. Region: CPU quarter, est 300 s; stop after one comparison or first mismatch/STOP/deadline. Matching pre/post hashes do not exclude in-place mutation between observations. Publish only when the parent’s real close and journal exist; fixture smoke cannot satisfy this result.
        · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
        · class: non-inference
        · done when: After claim close and journal retention, the separate post-capture comparison retains the required hashes and reports whether model identity matches preflight.
        · gate: TU-DTAP-2-CRM-PAIR
- [x] **TU-HR-1 — Source-audit the tool-call rendering path per served model** (intake-1339#03,
  dive-verified). Does each model receive tool definitions and emit tool calls in **its own chat
  template's native convention**, or do we impose one house format across a mixed Qwen / gemma4 /
  GLM-5.2 fleet? We do not post-train, but every model we serve was post-trained by its vendor under
  that vendor's harness, and the schema-shift tables are the mechanism by which a mismatch becomes
  **our** brittleness. The failure signature is greppable in existing traces: plausible-looking
  non-existent tool names (`GoTo(...)`, `GoToLocation(...)`, `goto_dresser()`). **Read-only audit, no
  inference.** Zero compute. ✅ 2026-12-01 DONE (`epyc-inference-research` `ae2cb154a`, pinned to `epyc-orchestrator@907040b2` & `epyc-inference-research@d83f48f59`, `repos/epyc-inference-research/docs/reports/tu-hr-1-tool-call-rendering-audit-20261201.md`, `repos/epyc-inference-research/data/c26-campaign-20261130/TU-HR-1-AUDIT.json`): source-bound per-served-model audit covering routes (`/v1/chat/completions` vs `/completion` fallback on `:8083` when `thinking_roles_chat_lane=False`), tool schema forwarding (`x_tool_mode="client"` verbatim vs REPL `CALL(...)` flattening & `/chat` ignore), template authority (`1443ea9a...jinja` on `frontdoor`/27B, Unsloth GGUF `12827f24...` on Q38FN, `worker_vision` no `--jinja` & `dev`/retired/unserved families marked `UNVERIFIED`), and bounded trace scan (`0` live schema-shift hits).
      · class: non-inference
      · done when: A source-bound per-served-model audit records routes, tool schema forwarding and template authority, marking unresolved identities unverified.
- [x] **TU-GR-1 — Grader isolation clause.** Add a test to the tool-use harness proving graders and reference artifacts are structurally unreachable from the agent (container mount or separate uid, outside any git worktree the agent can read); done when the test exists and fails on a deliberately reachable grader. ✅ 2026-12-01 DONE (`epyc-inference-research` `ae2cb154a`, `repos/epyc-inference-research/scripts/benchmark/grader_isolation.py`, `repos/epyc-inference-research/scripts/benchmark/tests/test_grader_isolation.py`, `repos/epyc-inference-research/data/c26-campaign-20261130/TU-GR-1-GRADER-ISOLATION.json`): enforces 5 structural reachability vectors (`worktree_or_root_containment`, `container_mount_overlap`, `posix_uid_gid_reachability`, `hardlink_inode_collision`, `git_worktree_leakage`) with deliberate reachable-grader mutation failure proof (`12/12` pytest PASS, `0` ruff).
      · class: non-inference
      · done when: A grader-isolation test detects a deliberately reachable grader and checks the specified agent boundary.
- [x] **TU-LED-1 — Solve-failure ledger (observe-only).** Buckets ran-out-of-time / failed-verification / no-valid-tool-call, with gains AND give-backs; first-try-valid-call %, repair-recovery %, tokens spent on still-failing tasks. `intake-1355#record`. ✅ 2026-12-01 DONE (`epyc-inference-research` `8b171b30a` + `564108ff4`, `repos/epyc-inference-research/data/c26-campaign-20261130/{TU-LED-1-SOLVE-FAILURE-LEDGER.json,res_dec01_tu_led1_failure_ledger.patch}`): landed observe-only `scripts/benchmark/solve_failure_ledger.py` + `tests/test_solve_failure_ledger.py` (`9/9` PASS, `0` ruff) reporting `ran_out_of_time` / `failed_verification` / `no_valid_tool_call`, paired gains & give-backs, `first_try_valid_call_pct`, `repair_recovery_pct`, and `tokens_spent_on_still_failing_tasks`; replayed 99-task `benchmarks/results/eval/3way_20260410_080518.jsonl` (`gains=14, give_backs=25, net=-11, still_failing_tokens 23750->10259`) + 6-task tool-use fixture (`gains=3, give_backs=1, first_try 60%->83.33%, repair 50%->100%`).
  - 2026-11-01 partial, original box remains OPEN: APP implementation `8b9e4f8bb038addaf8c993e797b0b004ab1803bf`, published through `bacfbf76533745fc4ffa083256e910cfe10f50f9`; [source-bound proof](https://github.com/pestopoppa/epyc-orchestrator/blob/bacfbf76533745fc4ffa083256e910cfe10f50f9/docs/evidence/tu-led-registry-validation-20261101/SOURCE-COMMIT.md). A request-local observer captures actual registry argument-validation outcomes, caps capture at 4,096 calls, and retains omitted/unknown coverage. Optional reporting accepts explicitly graded paired outcomes and graph-episode cost only. Native carrier controls 10/10 and post-merge regressions 110 passed, one legacy-condition skip and one host-mutating startup exclusion. Task-level first-try validity, repair recovery, verification failure, no-valid-call and timeout buckets remain unmeasured; registry validation is not their proxy. The stale workspace TOC adapter failed its episode-token canary, while the reviewed adapter snapshot passed; no live wiring, inference or completion credit. Existing TOC source/VB task registration is extended in ROOT `d4593785d6425672581daa91b10ae1232097850a`, with no new grading ladder. [no-belief: partial prospective instrumentation and conformance controls only]
      · NEEDS-OWNER: Create and ground the required brief sidecar; this audit lane may edit only this handoff.
      · class: non-inference
      · done when: The observe-only ledger reports the named task-level failure buckets, gains and give-backs, validity, repair recovery and failing-task token cost.
  - 2026-12-01 (Checkpoint #56 CLOSED — `epyc-inference-research` `8b171b30a` + `564108ff4`, `repos/epyc-inference-research/data/c26-campaign-20261130/{TU-LED-1-SOLVE-FAILURE-LEDGER.json,res_dec01_tu_led1_failure_ledger.patch}`): Landed observe-only `scripts/benchmark/solve_failure_ledger.py` + `tests/test_solve_failure_ledger.py` (`9/9` PASS, `0` ruff) classifying `ran_out_of_time`, `failed_verification`, and `no_valid_tool_call` with paired `gains`/`give_backs`, `first_try_valid_call_pct`, `repair_recovery_pct`, and `tokens_spent_on_still_failing_tasks`; replayed real 99-task `benchmarks/results/eval/3way_20260410_080518.jsonl` (`gains=14, give_backs=25, net=-11, still_failing_tokens 23750->10259`) plus 6-task tool-use fixture (`gains=3, give_backs=1, first_try 60%->83.33%, repair 50%->100%`).

### Research Intake Update — 2026-12-15 (NeurIPS 2026 Tier-S: `intake-4100`, zero checkboxes)
- **M3 (`intake-4100` `FAQ` active question selection monitor):** Prototype Factorized Active Querying over our existing historical model-by-question run ledger on CPU (measuring CI width vs uniform sampling) as a secondary complement behind `EV-CELEUS-FINITE-POOL-SHADOW-1` (`research/deep-dives/intake-20261215-neurips26/d05.md`).

### Dec 16, 2026 Morning Brief (`intake-4125..intake-4167`)

*Operator-approved 2026-12-16 via [`research/deep-dives/intake-20261216-dec16/stage3-plan.md`](../../research/deep-dives/intake-20261216-dec16/stage3-plan.md).*

- [x] **SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1** [non-inference] Extend offline speculative/PLE regression fixtures to validate cached quantized-activation source identity AND batch length jointly (adding dim-1024 vs dim-2048 coverage from `llm.asm#316`) plus PLE/MTP boundary checks comparing batch-1 vs verify logits/state, large vs small prefill chunks, and fresh-process long-context repeats before timing.
  - ✅ 2026-12-16 CLOSED (`epyc-inference-research@58d928857`, `scripts/analysis/spec_cache_identity_parity.py`, `tests/test_spec_cache_identity_parity.py` `10/10` PASS, `0` ruff, `data/2026-12-16/SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1.json`): 9/9 per-case synthetic contract verdicts (refusing aggregate-only pass) covering dim-1024 vs dim-2048 stale cache collisions on incomplete keys vs joint `(source_id, dim, batch_len, quant_dtype)` key, batch-1 vs multi-token verify logits/recurrent/KV parity with planted-drift catch, chunk-size invariance, and separate-process long-context determinism. [no-belief: offline-regression]
      · done when: New identity/batch-length and PLE/MTP boundary regression tests pass deterministically on synthetic and frozen fixtures.
      · gate: none        · inputs: `research/deep-dives/intake-20261216-dec16/d02.md` `research/deep-dives/intake-20261216-dec16/w1a.md`
