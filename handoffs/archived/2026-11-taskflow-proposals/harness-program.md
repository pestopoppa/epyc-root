# Archived unaccepted taskflow proposals from harness-program.md (2026-11-29)

- [ ] **S4 Omega A/B**: measure turns per task, token cost per task, and accuracy delta. This gates suggestion, verbosity, and any extra tool-surface changes. Reporting contract (absorbs the two metric rows below): report Main Model Token Efficiency (mean reward / mean main-model trajectory tokens, normalized to the no-scaffold arm) beside total tokens and wall-clock, and the critical-path step count sum_t(S_main + max_i S_sub,i), so a scaffold cannot win by relocating cost onto sub-calls.
  - [ ] **S4.p1** [inference] Map the S4-T1 fields to the epyc.autokernel.actor_call_metrics.v1 names and definitions, and state whether tokens_generated means tokens.output summed over steps, reasoning tokens included. NEEDS-OWNER
        · done when: A field-mapping table lists every S4-T1 field beside its actor_call_metrics.v1 name, and tokens_generated is marked as tokens.output summed over steps with reasoning included.
        · proposed-by: taskflow 2026-11-20T11:11Z        · parent: S4
  - [ ] **S4.p2** [inference] Run the no-scaffold and scaffolded arms on the same task set and log per-task turns, total tokens, wall-clock, and accuracy. NEEDS-OWNER
        · done when: A results file has one row per task per arm, with turns, total tokens, wall-clock seconds, and accuracy populated for both arms.
        · proposed-by: taskflow 2026-11-20T11:11Z        · parent: S4
  - [ ] **S4.p3** [inference] Compute Main Model Token Efficiency normalized to the no-scaffold arm and the critical-path count sum_t(S_main + max_i S_sub,i) from the results. NEEDS-OWNER
        · done when: A summary table reports normalized Main Model Token Efficiency, total tokens, wall-clock, and critical-path step count, each with its unit recorded.
        · proposed-by: taskflow 2026-11-20T11:11Z        · parent: S4
  - [ ] **S4.p4** [inference] Tag each row's unit as REPL turns or opencode steps and file the comparison for INF-78 OAB-4 without equating the two units. NEEDS-OWNER
        · done when: The filed comparison states the unit for every row and contains no statement that equates REPL turns with opencode steps.
        · proposed-by: taskflow 2026-11-20T11:11Z        · parent: S4

- [ ] **Strategy-prompt-length ablation.** intake-867 measured an explicit task-strategy prompt cutting Sonnet 4.6 rollout time **90s → 30s (3x)**, and a 200-token compressed variant converging *lower and less stably* than the 1500-token original. Both directions matter for us: our agent roles may be under-specified (leaving 3x turn-time on the table) or over-compressed (paying instability for token savings). Pure prompt-side A/B on existing roles — no training, modest inference. Candidate arm alongside the S4 Omega A/B above.
      · class: inference
      · section: Audit catch 2026-07-21 — two cheap levers from intake-867 that were never filed
  - [ ] **Strategy-prompt-length.p1** [inference] ablation. intake-867 measured an explicit task-strategy prompt cutting Sonnet 4.6 rollout time 90s → 30s (3x)… NEEDS-OWNER
        · done when: Results file has one row per task per arm (baseline and strategy-prompt) with turns, wall-clock seconds and tokens filled, plus a summary of paired time and turn deltas with run-to-run spread.
        · stop rule: Q: does an explicit strategy prompt change rollout time/turns vs current role prompt? Effect: paired per-task diff; error: run-to-run spread. Checkpoint per S4 pair. Stop when paired effect is clear. Futility: backend fault or deadline.
        · proposed-by: taskflow 2026-11-20T11:11Z        · parent: Strategy-prompt-length

- [ ] **UFH14-A7 (intake P7). Hybrid re-prefill when the next turn's history diverges inside the previous output.** Code read of frozen v10 `ffc1bac82` plus the F12 wire logs. Report and scripts: `/mnt/raid0/llm/tmp/p6p7-20261003/`. [check: is A7 a finished code-read finding (close it with [belief: cc] citing /mnt/raid0/llm/tmp/p6p7-20261003/ or its committed report) or does a build task remain? Name the task or close]
  - **Mechanism.**
    - Context checkpoints are created at only one call site, in the prompt-processing loop (`tools/server/server-context.cpp:3725`).
    - They are taken at user-message starts and at 4+n_ubatch and 4 tokens before the prompt end (`:3640-3666`, `:3696-3726`).
    - None is taken during or at the end of generation. `--ctx-checkpoints` (default 32) and `--checkpoint-min-step` (default 8192; `common/common.h:633-634`, `common/arg.cpp:1520-1535`) govern prefill only.
    - The intake guess that every turn recomputes the previous output (intake-1827#record notes) is **refuted for the common case**. When the next prompt extends the cached tokens exactly, the live recurrent state is already at the end of the previous output and is used as is. On 179 of 230 follow-on F12 turns, `cache_n` = previous prompt + previous output, with zero re-prefill.
    - The checkpoint matters only when the re-rendered history differs from the generated tokens. The hybrid `pos_min` test (`:3397-3399`, `:3450-3464`; recurrent `seq_rm` rolls back at most `n_rs_seq` tokens, `src/llama-memory-recurrent.cpp:191-200`) then forces a restore, and the newest usable checkpoint is the previous prompt end minus 4.
  - **Measured.**
    - 41 of 230 turns (17.8%) show `cache_n` = previous prompt − 4 exactly, with re-prefill = previous output + 4.
    - Cost: 224,863 tokens and 705 s over 8 calls, 14.8% of all prefill time and 2.5% of wall time.
    - Divergence points come from `selected slot by LCP similarity` in the server-window logs (35 turns). 13 diverge in the first third of the previous output (reasoning), 10 in the middle, and 12 in the last 10% (message or tool-call tail).
    - An end-of-generation checkpoint would save **0** tokens, because every divergence precedes the end.
  - **Next steps, in order.**
    1. *Root cause, no code.* Set `LLAMA_SERVER_SLOTS_DEBUG=1` on the next :8083 relaunch. It prints the old and new tokens at the mismatch (`server-context.cpp:3407-3447`). Then classify each case: template re-render (fix in `epyc-qwen3x-v1-terse.jinja` or the Responses-to-chat conversion) or non-canonical re-tokenization of sampled text. A render-side fix recovers up to the full 705 s per 8 calls.
       - *Infra ready, 2026-10-03 (workspace-ec; a note only, the step stays workspace-89's).* No hand edit at relaunch
         is needed. Orch main aa1d6894 adds `orchestrator_stack.py reload architect_critic --diag-env-override
         LLAMA_SERVER_SLOTS_DEBUG=1 --experiment-id <ID> --override-ttl-s <N>` (N ≤ 14400). The override is recorded
         in `logs/env_overrides/<component>.json` and attested as a declared, time-bound warning (an ERROR after
         expiry). `python -m scripts.server.env_override readback --port 8083 --expect-declared` proves it, and a
         plain `reload` undoes it. Agreed scope: the A3/A4 multi-turn GPU window only, TTL ≤ 4 h (re-apply if longer).
         With debug ON, every `/slots` GET detokenizes the full slot prompts in the server loop, so it is not for heavy
         traffic. Applying it is UFH14-DIAG-EC-a below.
    2. *Only if the cause cannot be removed: experimental-tree code on `llama.cpp-experimental`.* Add generation-time checkpoints every N generated tokens for RS/hybrid slots, in the decode path beside the existing per-round speculative checkpoint (`server-context.cpp:3146-3184`). Each is about 144 MB of 27B linear state (`intake-1847#01`). Restore then lands at the last checkpoint at or before the divergence point. Replayed savings on the 35 located turns: N=1024 saves 92k tokens and 270 s (38% of the class); N=2048 saves 82k and 237 s; an ideal checkpoint exactly at the divergence point saves 105k and 309 s. No flag change in v10 achieves this.
    - **2026-11-21 re-scope against C17 (FR-UFH14-DIVERGE).** Script `scripts/analysis/ufh14_diverge_classify.py`, rows and summary in `artifacts/analysis/ak-tocspec-20261121/ufh14_diverge_41turns.json`; inputs the 8 retained F12 calls (`/mnt/raid0/llm/tmp/ds41-c95/results/C{2,4}/cxf{1,12}/r{1,2}`: `wire.jsonl` timings plus `server-8083-window.log`). Re-derived: 230 follow-on turns, **41 divergent** (`cache_n` = previous prompt - 4), 265,328 re-prefill tokens. First-divergence position = `f_keep` x the slot's previous `n_tokens` (cross-checked against `sim_best` x the new prompt length, resolution about +-35 tokens at 70k); 35 turns are located, 6 have no usable LCP line (LRU slot) and stay unlocated.
      | First divergence | Turns | Re-prefill tokens | PFXC-A1 end-of-generation checkpoint serves |
      |---|---|---|---|
      | earlier than the previous output (inside the prior prompt) | 0 | 0 | n/a |
      | template boundary, head (first 64 tokens of the previous output) | 2 | 2,021 | 0 |
      | inside the previous output | 31 | 216,972 | 0 (median position 66% of the output; quartiles 27% / 66% / 94%) |
      | template boundary, tail (last 64 tokens) | 2 | 6,085 | 0 (checkpoint is past the divergence by at most the LCP resolution) |
      | unlocated | 6 | 40,250 | not determinable |
      PFXC-A1 (C17, `--checkpoint-after-gen`, default on) writes its checkpoint at the end of generation, i.e. at the slot's full `n_tokens`; every divergent turn has its first divergence BEFORE that position (the located LCP is below the slot length in all 35), so the checkpoint cannot be restored and the turn falls back to prompt-end - 4 exactly as under v10. Counted separately as the done-when asks: turns whose post-generation checkpoint lies past the KEPT text (release `n_tokens` greater than prompt + reported output tokens, the stop-string-inside-accepted-drafts case): **0 of 41**; turns whose matching earlier checkpoint was erased by min-step thinning: **0 of 41 observed** (all 41 restored exactly the prompt-end - 4 checkpoint, so it existed), but v10 logs carry no checkpoint-creation lines, so thinning under C17's `checkpoint_min_step` 1024 is untested here (the PFXC-P1 verbose probe is the instrument). Cross-check: periodic checkpoints every 1,024 / 2,048 generated tokens would have saved 92,160 / 81,920 re-prefill tokens on the 35 located turns, matching the earlier located-turn replay (92k / 82k).
      **Verdict (the box's own rule, at least half not served by PFXC-A1): 35 of 35 located turns, at least 35 of 41 even if every unlocated turn were served = 85%, so a checkpoint box is filed: UFH14-A7-GENCKPT.** Scope note the rule does not capture: a template-stable-end checkpoint alone serves only the 2 tail turns (about 3% of re-prefill tokens); the 31 inside-output turns (82% of the tokens) need a generation-time checkpoint policy or the root-cause render fix (step 1, UFH14-A7.p1), so the new box carries both.
      · class: non-inference
      · inputs-missing: `/mnt/raid0/llm/tmp/p6p7-20261003/`
      · section: Phase A — demonstrate on the 27B (production Qwen3.8-27B Q8_0, DFlash2, :8083)
  - [ ] **UFH14-A7.p1** [non-inference] Relaunch :8083 with LLAMA_SERVER_SLOTS_DEBUG=1 via orchestrator_stack reload architect_critic --diag-env-override, then classify each of the 35 located divergence turns as template re-render or non-canonical re-tokenization. NEEDS-OWNER
        · done when: A per-turn classification table covers all 35 located turns, and env_override readback --port 8083 --expect-declared succeeds.
        · proposed-by: taskflow 2026-11-20T11:11Z        · parent: UFH14-A7
  - [ ] **UFH14-A7.p2** [non-inference] Decide whether UFH14-A7 closes as a finished code-read finding or names a remaining build task, and record the outcome in the backlog. NEEDS-OWNER
        · done when: The A7 line is marked with [belief: cc] citing /mnt/raid0/llm/tmp/p6p7-20261003/, or it names the remaining build task ID.
        · proposed-by: taskflow 2026-11-20T11:11Z        · parent: UFH14-A7
  - [ ] **UFH14-A7.p3** [non-inference] Only if the cause cannot be removed, add generation-time checkpoints every N generated tokens for RS/hybrid slots on llama.cpp-experimental, beside the per-round checkpoint at server-context.cpp:3146-3184. NEEDS-OWNER
        · done when: A commit on llama.cpp-experimental adds the checkpoint code, and a replay on the 35 located turns reports token savings for each N, including N=1024.
        · proposed-by: taskflow 2026-11-20T11:11Z        · parent: UFH14-A7
  - [ ] **UFH14-A7-GENCKPT** [non-inference] Add the generation-time checkpoint policy for RS/hybrid slots on a fresh llama.cpp-experimental branch from C17: a checkpoint every N=1024 generated tokens plus a checkpoint at the template-stable end (the last position before the trailing template tokens, so a re-rendered tail still restores), behind a default-off knob, beside the per-round checkpoint at `server-context.cpp` (superseding UFH14-A7.p3 as the build box; p1 root-cause stays separate) (FR-UFH14-DIVERGE verdict 2026-11-21, intake-2758#record, intake-2772#record, intake-2787#record).
      · done when: one commit on the experimental branch with the knob and a unit test; an offline replay of the 35 located divergence LCPs in `artifacts/analysis/ak-tocspec-20261121/ufh14_diverge_41turns.json` through the policy reproduces at least the 92,160-token saving at N=1024 and serves the 2 tail-boundary turns; the footprint is stated (about 144 MB of 27B linear state per checkpoint, ctx-checkpoints cap) and the served-shape check is left to a separate inference row
      · gate: none        · inputs: `artifacts/analysis/ak-tocspec-20261121/ufh14_diverge_41turns.json`
