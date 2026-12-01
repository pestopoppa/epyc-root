---
name: kernel-promotion
description: Run the production kernel promotion end to end — derive scope, prove the rollback anchor, build a relocatable candidate, gate it against the incumbent on speed and quality, emit ONE ratification package for the operator to sign, then cut the freeze and verify it serves. Use when promoting a champion kernel to production (v-next), or when asked to run the kernel promotion runbook.
---

# Kernel Promotion

One entry point for promoting a champion kernel to production. The operator asks for a promotion;
this skill derives every fact it needs, runs the gates, and stops ONCE for a signature.

## The contract

```
0. rollback anchor   archive the OUTGOING kernel, versioned + self-contained, and PROVE the rewind
1. derive scope      scripts/scope.sh — never quote prose
2. build candidate   relocatable ($ORIGIN), COMPLETE target set, in kernels/builds/
3. pre-flight        RUNPATH assertion · standalone linkage · binary-set parity vs the anchor
3b. LOAD-ONLY        scripts/loadcheck.sh — open every in-scope (model, drafter) pair, once
3c. ISA AUDIT (gpu)  gfx90a_isa_audit.py audit ×2 + diff vs the incumbent — no GPU timing until it passes
4. gates             promotion_gates.yaml: speed + quality per derived model, vs the CURRENT floor
5. package           scripts/package.sh — one artifact, fixed key set, the REWIND (all 3 steps)
6. OPERATOR SIGNS    one signature, one place  ← the only human gate
7. freeze            branch cut · overlay bake · verifier constants · CLAUDE.md block · repoint
8. stack change      hand to `stack-change` phases 7–8; do not re-implement them
9. post-promotion    marker sweep · champion reseed · serving proof
```

**The promotion is not complete until step 9's serving proof passes.** A store repoint alone is a
HALF promotion: production serves the new kernel while `verify_llama_cpp.sh` still attests the old
one and passes. Never report a repoint — or a freeze with the derived layer unregenerated — as a
completed promotion. (2026-09-22: reported complete twice while the freeze side was undone.)

## Why this is a skill and not a runbook

Every factual claim a prose runbook makes about this system rots. Measured 2026-09-21/22, all in
one promotion: the scope counts in the prose were stale AND the promotion then broke the scope
tool itself; "Neither registry changes. No launcher changes." was false (21 files); the guard's own
remediation string pointed at a numa-blind wrapper that compiles the wrong lineup; there was no
binary-set check, so a 2-binary kernel was promoted where the incumbent shipped 92; and there was
no relocatability assertion, so the candidate was not promotable at all.

So: **derive, never describe.** Run the tool instead of quoting its output. Assert mechanically
instead of eyeballing a grep. Diff against the anchor instead of trusting a hardcoded list.

## Step 0 — the rollback anchor, FIRST

The most load-bearing step, and the one the old runbook made impossible. `kernels/archive/` sat
empty from 2026-07-31 to 2026-09-21 because step 6 said to archive "the old build dir" while
`production/<B>` pointed INSIDE a source tree at an accretive artifact directory — there was no
old build dir. The anchor was materialised on 09-21 and **needed within hours**, when a promoted
kernel turned out to be incomplete.

```bash
scripts/anchor.sh <backend>     # archive + verify the OUTGOING kernel; refuses if it cannot rewind
```

The anchor must be a versioned, self-contained directory (`$ORIGIN`, linkage proven with
`LD_LIBRARY_PATH` UNSET), carry `PROVENANCE.md` + `SHA256SUMS`, and the rewind must be
**demonstrated**, not assumed. A drill that depends on an anchor a later step creates is not a drill.

## Step 1 — derive scope

```bash
scripts/scope.sh                       # both backends, reconciled against the store
scripts/scope.sh --backend gpu --json scope-gpu.json
```

It refuses three things, each of which produced a WRONG derived answer rather than an
absent one: an **empty** backend scope (a gate of zero roles silently skips half a
promotion); a scope whose `binary_path` does not resolve to the current
`kernels/production/<backend>` target (the priors pin the RESOLVED build dir, so between
a repoint and the phase-9 regeneration they name the OUTGOING kernel); and a role
pointing at a GGUF that no longer exists.

Never trust prose counts. Derive scope BEFORE the repoint and again AFTER the step-8 regeneration
— never in between, when the priors still name the outgoing build dir. `scope.sh` refuses a scope
taken in between rather than returning it.

**Never add a path-substring backend marker.** Two consumers classified backend by sniffing a
build path (`"build-hip" in p`; `hip|rocm|gfx` on argv[0]). The moment the store pointed at a
versioned dir, one reported `gpu: 0 roles` and the other reported every GPU role as `cpu` —
silently. Resolve through `kernel_paths.backend_dir()`.

## Steps 2-3 — build and pre-flight

`scripts/preflight.sh <build-dir> <backend>` asserts, and FAILS on:
- RUNPATH is exactly `$ORIGIN[:/opt/rocm/lib]` — no absolute paths, **no empty element** (an empty
  element makes the loader search the CWD). `grep RUNPATH | grep ORIGIN` passes on
  `/abs/path:$ORIGIN` and is not an assertion.
- ggml resolves inside the tree with `LD_LIBRARY_PATH` **unset**.
- **binary-set parity vs the anchor**, executables only. Sonames are versioned and will always
  differ; comparing `ls -1` can never be empty.
- the companion tools the orchestrator resolves through the store exist.

## Step 3b — load-only preflight, BEFORE any bench

```bash
scripts/loadcheck.sh <build-dir> --backend cpu          # dry run: asserts, loads nothing
scripts/loadcheck.sh <build-dir> --backend cpu --apply  # one load per (model, drafter)
```

One load per **distinct (model, draft model) pair** in the derived scope, at a small
context, `--no-warmup`, no requests. Minutes.

The pair, not the model, is the unit: on 2026-09-22 the champion could not load the
**gemma4 MTP drafter** — contradictory `n_layer_nextn` invariants for a standalone NextN
head — and four of eight gated CPU roles were unservable. A target-only load passes that.
It was found by a failed bench arm an hour into a bench window; this check would have
found it before the window opened.

`--apply` starts one server at a time and stops **the PID it captured**: SIGTERM, confirm
dead, escalate to SIGKILL. It never matches a process name.

## Step 3b' — fold gate record (Vidya)

**Mandatory Pre-Fold Check:** Before folding any branch into a promotion candidate, verify against the `NO-FOLD List` in [`docs/reference/kernel-manifests/README.md`](../../../docs/reference/kernel-manifests/README.md) (hard exclusions including `feature/tree-draft-v6`, `inf70/sync17-fix2`, and `inf70/retest1-fix1`).

Every fold-gate launch (once for `cpu`, once for `gpu`) passes `--record-json` and is ingested
afterwards; the text log alone is not ingestable. Tool: research `scripts/kernel_rnd/fold_gate/fold_gate.py`.

```bash
RUN=<run-dir>
python3 /mnt/raid0/llm/epyc-inference-research/scripts/kernel_rnd/fold_gate/fold_gate.py \
  --base-image $STORE/<kind>-<old>/bin --new-image $STORE/<kind>-<new>/bin \
  --src-repo /mnt/raid0/llm/llama.cpp --base-commit <old sha> --cand-commit <new sha> \
  --record-json $RUN/fold_gate_record_<kind>.json
python3 scripts/vidya/cli.py ingest champion-fold-gate --path $RUN --as-of <ts> --only-new
```

## Step 3c — gfx90a ISA audit, BEFORE any GPU timing (INF03-REGAUDIT-2)

Zero-GPU and static: it reads the two `libggml-hip.so` files and never builds or launches
anything. It runs in about 10 s per library. The tool lives in the research repo
(`scripts/kernel_rnd/gfx90a_isa_audit.py`, research ≥ `e603216f`; see its README). `diff`
compares two audit JSONs, not two libraries, so audit each side first:

```bash
A="taskset -c 72-79 python3 /mnt/raid0/llm/epyc-inference-research/scripts/kernel_rnd/gfx90a_isa_audit.py"
E=<evidence-dir>; mkdir -p $E/isa_audit     # subdir: package.sh folds every top-level *.json in $E as a gate
INC=$(readlink -f /mnt/raid0/llm/kernels/production/gpu/libggml-hip.so)   # incumbent, via the store
CAN=$(readlink -f <candidate-build-dir>/libggml-hip.so)                    # kernels/builds/gpu-<date>-<sha>/bin
$A audit $INC --category BASELINE  --source-commit <incumbent-sha> --json $E/isa_audit/incumbent.json
$A audit $CAN --category CANDIDATE --source-commit <candidate-sha> --json $E/isa_audit/candidate.json
$A diff $E/isa_audit/incumbent.json $E/isa_audit/candidate.json \
   --families mmq,fattn_mma,fattn_wmma,mmf --json $E/isa_audit/diff.json --quiet-info
```

`diff` exits 1 on any FAIL: more VGPR spills, more hot-loop spill reloads, more hot-loop
`v_accvgpr` copies, AGPRs appearing (0 to >0), or lower waves/SIMD. It exits 0 when there is
no FAIL (WARNs are listed and do not change the exit code). **Exit 1 means stop.** Do not
open a GPU timing window. Either fix the candidate, or accept each FAIL **by name** (kernel
plus check) in the package with the operator's signature. Write `$E/gpu_isa_audit.json`
with `status` (`pass`, or `waived` plus `accepted_fails`), the FAIL/WARN counts from
`diff.json`, and the three file paths. `package.sh` then refuses a package without it
(the `gpu_isa_audit` gate in `promotion_gates.yaml`). The `--category`/`--source-commit`
flags let the audits project SC84 claims, and an audit without them projects none.

## Step 4 — gates

### Resident CPU request-plan preparation (V9-8)

`scripts/resident_plan.py --cohorts <cohorts.json> --out <plan.json>` prepares a
deterministic schedule; it does not launch servers or produce gate evidence. The input
is an ordered JSON array of `{scenario, nominal_context, request_body}` objects. Each
request body explicitly sets `cache_prompt: false`, `temperature: 0`, and a fixed `seed`,
with either native completion or chat-completion prompt and token-limit fields.

The plan contains five ABBA quartets (ten measured requests per arm), alternates the
first arm across cohorts, and declares one excluded 64-token warmup per arm. Request
keys, bodies, and the schedule are hashed and validated before output. Its
`observation_only` status grants no measurement authority. V9-8 still requires the
resident lifecycle runner, sealed evidence and comparator, incumbent-vs-itself
calibration with fresh-server fallback, isolated hot stack, parity pack, and prospective
human ratification before resident results can replace existing promotion gates.

`scripts/benchmark/kernel_promotion_resident_runner.py` (from the root repository)
implements the observation-only CPU lifecycle. Without `--apply` it validates the
canonical plan, pinned binaries and K35 recipe without launching a server. Live
execution requires a provider-authored `region-lock` open receipt for CPUs 0-95,
matching live parent flocks, isolated ports and an explicit split/unified KV mode.
It loads the arms sequentially, records excluded warmups and each scheduled request,
and verifies captured-PID cleanup. Resident failure exits 78 and preserves the
unchanged plan in `fresh-fallback.json`. Automatic fresh replay requires proved
resident cleanup and renewed live admission; it captures its results separately
and preserves the resident failure verdict. Each fresh measured request gets a new
server and an excluded warmup, retaining its original body and schedule key.
`--fresh-only` exercises this observation-only path directly. Capture schemas are
deliberately distinct from sealed promotion evidence. Fixture tests live in
`tests/test_kernel_promotion_resident_runner.py` and
`tests/test_kernel_promotion_fresh_replay.py`; run these and the plan tests under
an available region claim or the diagnostic row's reserved publisher smoke before
using the instrument for any decision. Sealing, the parity/comparison pack and
prospective human ratification remain required.

Speed per derived model, candidate vs incumbent, **each at its own best recipe** (recipe-to-recipe;
never force one kernel through the other's configuration). Quality per the incumbent's recorded
suites, same pinned questions and seed.

**Presence gates first:** the candidate must pass the presence gate of every `in champion` row in the
kernel's release manifest, and every `pending fold` row must be resolved before the freeze — rules in
[`docs/reference/kernel-manifests/README.md`](../../../docs/reference/kernel-manifests/README.md).

**Which suites, which roles, what n: [`promotion_gates.yaml`](promotion_gates.yaml).**
Before it existed, "the incumbent's recorded suites" resolved to nothing — v9 and v10
both ran MMLU-Pro + GPQA on `worker_general` and `architect_critic` at n=200/195 by
convention carried in someone's head. `package.sh` reads that file and refuses a package
that gates on less than the incumbent did. Adding a gate there makes every later package
fail until it carries one; removing one, or lowering an n, is an operator decision and
goes in `waivers` with the signature that carried it.

**Do not gate on text equality.** Spec-dec-on vs -off is not bitwise stable and the INCUMBENT fails
it too — different batch shapes change float summation order and flip argmax at near-ties. Quality
evals are the gate; `P-PARITY-1` (n>=5) if parity is wanted, never a 1-prompt smoke check.

## Step 5 — the package

```bash
scripts/package.sh --candidate <sha> --out <file> [--evidence <dir>]
scripts/package.sh --check <file>       # validate one that already exists
```

The required key set is **not a list in the script** — it is every gate marked
`required: true` in `promotion_gates.yaml`, so the schema and the gates cannot drift
apart. `package.sh` derives the store facts itself (resolved target, `llama-server`
digest, `--version`, the newest archive anchor, the rewind commands) and folds in one
`<gate>.json` per gate from `--evidence`. It exits non-zero naming every missing gate,
every gate whose result carries numbers but **no `status`**, and a `rollback` section
without its `regeneration_command`.

The required keys exist because v9's qualification carried `relocatable_runtime` and
`rollback_rehearsal` and v10's silently dropped both. Run against v10's own qualification
artifact on 2026-09-22 it named exactly those two, plus `binary_set_parity` and the
`store`/`rollback`/`scope` sections. A fixed schema makes a gate impossible to lose.

## Step 6 — the signature

Stop. A production freeze/cutover is a human-only trust boundary. Present the package; do not move
the symlink, cut the branch, or edit a verifier without it.

## Step 7 — the freeze (operator-authorized)

Branch cut at the candidate commit, frozen tree checked out to it, **agent-file overlay baked**
(`docs/reference/agent-config/llama-tree-overlay/`), cutover manifests, ratification artifact
mirroring the previous freeze's schema, `verify_llama_cpp.sh` constants, the CLAUDE.md freeze
block, and the store repoint.

Expect the permission classifier to gate writes to the frozen clone. That is correct — surface it
rather than routing around it.

## Step 8 — the stack change. COMPOSE, do not re-implement.

**A promotion ENDS IN A STACK CHANGE.** Moving the store symlink changes what every role
launches, which is the same event as changing the lineup: same compile order, same guards,
same serving proof. So this phase is [`stack-change`](../stack-change/SKILL.md) **phases
7–8**, called, not copied. Do not re-derive its order here and do not write a second
bring-up path.

```bash
cd /mnt/raid0/llm/epyc-orchestrator
uv run python scripts/registry/stack_change_pipeline.py update --numa-mode <declared>
uv run python scripts/registry/stack_change_pipeline.py check --run-promotion-gate
```

**The promotion carries its serving config** (operator, 2026-11-24, C22 onward). The package (step 5)
includes the champion serving-config artifact
(`docs/reference/kernel-manifests/serving-configs/<champion>.serving-config.json`: optimal config,
2-3 named alternates and the tradeoff table, with provenance per entry). Step 8 writes the registry
`serving_shape` for every served model and role, plus its alternates, from that artifact, and runs the
stack-change preflight on it. The one operator signature in step 6 covers both the kernel and this
registry write; there is no second signature. A package without the artifact is incomplete.
Implementation: PROMOTION-REGISTRY-SERVING-1 in `handoffs/active/kernel-champion-and-promotion.md`.

Mechanics (all of it lives in `package.sh` and the orchestrator's
`scripts/registry/serving_config_registry.py`; the registry slot is `serving_shape.alternates:
{<name>: {argv_delta, provenance}}`, validated by `compile_lean`):

```bash
scripts/package.sh --candidate <sha> --out <pkg.json> --evidence <dir> \
    --serving-config docs/reference/kernel-manifests/serving-configs/<champion>.serving-config.json
```

Step 5 emits three sections into the package: `serving_config` (path + sha256), `registry_diff` and
`registry_dry_run`. `package.sh` validates the artifact with
`scripts/champion/serving_config/validate_serving_config.py` (the one parser; the orchestrator script loads
it too and also checks `registry_serving_shape` for drift against the master). Only MEASURED entries are
written: a measured `optimal.config` maps onto `server_mode.<role>` knobs (`np` -> `slots`,
`cache_ram_mib` -> `cache_ram`, `ctx_checkpoints`, `serving_shape.{n_ctx,batch,ubatch,kv_unified,kv_quant}`;
a value equal to the registry's is not an op, so an optimum that is the served recipe yields an empty
diff), and a measured alternate becomes `serving_shape.alternates.<name>`. PENDING entries are skipped,
never written, and listed in `registry_diff.skipped_pending` so the package shows what the signature does
not cover. `registry_dry_run` is the diff applied to a COPY of the master in a scratch dir, then
`stack_change_pipeline.py update` + `check` on a scratch repo copy, with the live registry digest compared
before and after. `package.sh --check` fails if the artifact is missing, invalid, changed since assembly, or
the dry-run is not `pass` or lacks its `host_state_carve_out` record.

**Host-state carve-out (explicit, operator-visible).** The pipeline's live-host steps
(`runtime_attestation`, `declared_env_attestation`) read listeners on the declared stack ports, not the
registry under test; another session's server there fails them on the unmodified master too. The dry-run
therefore does not fail on them, but records `registry_dry_run.host_state_carve_out` (excluded steps, the
failures actually excluded in this run, rationale) and `package.sh` prints it on every assemble and check.

Step 8 makes the SIGNED diff's edits in the master (research registry) and commits them there. The master
is hand-commented YAML, so that is a text edit of exactly the lines `serving_config_registry.py diff`
prints (one `path: old -> new` line per op); `serving_config_registry.py apply --diff <diff> --out <copy>`
(data only, comments dropped, refuses a master that drifted from the diff's recorded olds) is the
cross-check that the edited master equals the rehearsed one. Then run the `update` / `check` above on the
live tree. The diff, not the artifact, is what the operator signed.

The master registry is read from research origin/main by default; never sync or edit the shared research clone to make a rebuild work; pass `--research-registry` only for a deliberate alternative checkout.

The derived layer pins a resolved `binary_dir`/`binary_path`/`ld_library_path` PER ROLE, so it goes
stale the instant the symlink moves — **in either direction**, which is why a rewind is three steps,
not two (`anchor.sh` prints all of them). **Never** use `python -m src.registry.stack_priors` or the
guard's `RECOMPILE_PRIORS_COMMAND`: no `--numa-mode`, compiles the legacy single-instance lineup
while production declares `numa_mode: both`.

If the promotion also changes which models serve, it is not two workflows: state the intent and run
`stack-change` from its phase 0, with this skill's phases 0–7 as its kernel input.

## Step 9 — post-promotion

Marker sweep, champion reseed off the newly frozen kernel, and prove it serves —
`scripts/verify_serving.sh` checks argv[0], **`/proc/<pid>/maps`** (three ggml generations live on
this host; a binary inheriting the wrong tree's ggml answers normally and computes wrong, and `ldd`
cannot settle it because llama.cpp dlopens `libggml-hip.so`), per-port health, and real inference.

**Carry the champion's measurements forward as the new production baseline — never discard them.**
The kernel being frozen WAS the champion, so its last measured standing (the `champion-vs-production`
receipt, fold/keep-gate samples: protocol, samples, host state, date) IS the new production's baseline.
Write it as `loop-memory/production-baseline.<sha>.json` (via `production.py`'s writer) in the same step
as the champion reseed, before any old receipt is set aside. Origin: after the v10 promotion
(2026-09-22) the receipt was set aside and nothing carried over, so on 2026-10-04 the first post-v10
champion standing had no production baseline. The operator: "v10 was once a champion. We have those
measurements. The production promotion should have transferred those results." The single-arm standing
rule (operator, same day: "We have the production numbers already. You just need to measure the
champion") depends on this record existing.

## Never

- report a store repoint as a completed promotion
- skip the stack-change gate (`accepted_gaps.yaml`: "A bypass used four times running is not an
  escape hatch, it is the new default")
- promote a candidate built with a partial `--target`
- trust a scope number you did not just derive
- bench before `loadcheck.sh` has passed over the derived scope
- time a GPU candidate before step 3c's `diff` exits 0 or each of its FAILs is accepted by name

## Known gaps — code changes outside this skill (audit §4.6)

These are recorded, not deferred-and-forgotten: each needs a change in a repo this skill
does not own, so the skill names them at the point where it hits them.

- **§4.6.5 — step 7 hand-edits `verify_llama_cpp.sh` constants and the AutoKernel
  `PRODUCTION_BRANCH/COMMIT` pins.** Restated derivation: the ratification artifact
  should be the single expectation source that all of them read. Until then, re-pin every
  one of them in the same commit as the freeze and check them by `git rev-parse X == Y`
  **plus** "X is the branch the ratification names" — never by the branch existing, which
  is how AutoKernel stayed silently anchored to v9 after the v10 promotion.
- **§4.6.6 — the ratify script is per-promotion** (`ratify_v10_final_freeze_20260922.sh`,
  143 hand-written lines). It should be `ratify_kernel_freeze.sh --version N`, with
  `--apply` performing the branch cut and overlay bake under the operator's hands — the
  manual cut took two attempts (11:45, then 11:56 "already exists").
- **§4.6.9 — the champion reseed was 21 hand-touched files** (`61364621`). It needs a
  script that rewrites the pins from the ratification artifact.
