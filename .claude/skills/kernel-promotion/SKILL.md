---
name: kernel-promotion
description: Run the production kernel promotion end to end — archive and prove the rollback anchor, derive scope, build a relocatable candidate, run static/load/lean gates, emit ONE ratification package for operator sign-off, cut the freeze, run stack-change, and verify live serving. Use when the operator asks to promote a champion kernel to production (v-next).
---

# Kernel Promotion

One entry point for promoting a champion kernel to production. Derive every fact from tools, run the safety gates, stop **once** for operator sign-off, then cut over and prove serving.

## Contract

```
0. rollback anchor   scripts/anchor.sh <backend> — archive outgoing kernel + prove 3-step rewind
1. derive scope      scripts/scope.sh — compiled priors only, never prose counts
2. build candidate   relocatable ($ORIGIN[:/opt/rocm/lib]), COMPLETE target set, LLG ON, NO-FOLD checked
3. pre-flight        scripts/preflight.sh + check_hip_kernel_resources.py + unit tests + CH-24
3b. load-only        scripts/loadcheck.sh <build-dir> --backend <cpu|gpu> --apply
4. lean gate         recipe-to-recipe speed per derived model + KLD / test-backend-ops parity
5. package           ONE self-contained ratification JSON (store, scope, gates, CH-17, serving-config diff, rewind)
6. OPERATOR SIGNS    single human trust boundary — stop before moving symlinks or cutting branch
7. freeze            branch cut · overlay bake · verify_llama_cpp.sh pins · CLAUDE.md · store repoint
8. stack change      promote serving configs -> model_registry.yaml + stack_change_pipeline.py update && check
9. post-promotion    scripts/verify_serving.sh + baseline carry-forward + marker sweep + champion reseed
```

**A promotion is not complete until Step 9's serving proof passes.** A store repoint alone leaves `verify_llama_cpp.sh` and `stack_priors.yaml` pointing at the old kernel. **Derive, never describe.**

## Step 0 — Rollback Anchor (First)

```bash
scripts/anchor.sh <backend>
```

Archives the outgoing `/mnt/raid0/llm/kernels/production/<backend>` target into `/mnt/raid0/llm/kernels/archive/` (`PROVENANCE.md` + `SHA256SUMS`) and proves standalone linkage (`verify_ggml_linkage.sh` with `LD_LIBRARY_PATH` unset). Refuses if the outgoing link points into a live source tree or cannot rewind.

Record the **3-step rewind** in the ratification package:
1. **Store:** `ln -sfn <outgoing-dir> /mnt/raid0/llm/kernels/production/<backend>` (for both `cpu` and `gpu`).
2. **Tree:** `cd /mnt/raid0/llm/llama.cpp && git checkout <previous-production-branch>`.
3. **Derived layer:** `cd /mnt/raid0/llm/epyc-orchestrator && uv run python scripts/registry/stack_change_pipeline.py update --numa-mode <declared>` then `check --run-promotion-gate` (never `python -m src.registry.stack_priors`).

## Step 1 — Derive Scope

**The candidate is the tip of the champion branch, nothing else.** Read it, do not recall it:

```bash
python3 /workspace/scripts/kernel/champion.py status   # tip, gates, branches not yet folded in
```

A branch listed under `unfolded_branches` is not in the candidate. Merge it into `champion/llama-cpp`
(or `champion.py adopt <branch>` when it already contains the champion) before building, or it does
not exist at this promotion.

```bash
scripts/scope.sh
scripts/scope.sh --backend gpu --json scope-gpu.json
```

Derives exact in-scope roles and models from compiled priors (`kernel_freeze_scope.py`), refusing an empty backend scope, any GGUF missing on disk, or a `binary_path` that does not match `kernels/production/<backend>`.
- Derive scope **before** the store repoint and **after** Step 8 regeneration — never in between.
- Never quote prose role counts, and never classify backend by sniffing path substrings (`kernel_paths.backend_dir()` only).

## Step 2 — Build Candidate

Build into `/mnt/raid0/llm/kernels/builds/{cpu,gpu}-<date>-<sha>-v<N>/bin` with `SHA256SUMS`:
- **Relocatable RUNPATH:** `$ORIGIN` (CPU) or `$ORIGIN:/opt/rocm/lib` (GPU).
- **COMPLETE target set:** build all shipped executables/libraries — never a partial `--target` build.
- **Grammar support:** configure with `-DLLAMA_LLGUIDANCE=ON -DLLAMA_LLGUIDANCE_SOURCE_DIR=/mnt/raid0/llm/kernels/inputs/llguidance-v1.0.1-d795912/src` (pinned offline crates + standalone rustc).
- **Pre-fold exclusions:** check candidate branches against the `NO-FOLD List` in [`docs/reference/kernel-manifests/README.md`](../../../docs/reference/kernel-manifests/README.md) (`feature/tree-draft-v6`, `inf70/sync17-fix2`, `inf70/retest1-fix1`) and resolve manifest `pending fold` / `in champion` presence gates before freezing.

## Step 3 — Pre-Flight & Static Gates

1. **Linkage, RUNPATH, binary parity:**
   ```bash
   scripts/preflight.sh <build-dir> <backend>
   ```
   Fails unless RUNPATH is strictly `$ORIGIN[:/opt/rocm/lib]` (no absolute or empty element), `verify_ggml_linkage.sh` passes with `LD_LIBRARY_PATH` unset, and every executable shipped by the anchor is present in `<build-dir>/bin` (executables only; sonames are versioned).
2. **HIP kernel resources (GPU):**
   ```bash
   python3 /mnt/raid0/llm/epyc-inference-research/scripts/utils/check_hip_kernel_resources.py \
     <build-dir>/bin/libggml-hip.so --baseline <champion-baseline.json> --json-out <evidence>/hip_resources.json
   ```
   Require `0` violations vs champion baseline and `0` new spills on hot kernels. (`gfx90a_isa_audit.py` is an optional informational diagnostic only, not a hard-blocking diff against a months-old incumbent.)
3. **Travelling unit tests & CH-24:** pass `test-c27r6-champion-defaults`, `test-repack-parallel`, `test-grammar-llguidance`, and confirm no ungated `/tmp/qwen4exp-builds` path remains (`CH-24`):
   ```bash
   ! strings <build-dir>/bin/libllama*.so | grep -qF '/tmp/qwen4exp-builds'
   ```

## Step 3b — Load-Only Preflight

```bash
scripts/loadcheck.sh <build-dir> --backend <cpu|gpu>          # dry-run assertions
scripts/loadcheck.sh <build-dir> --backend <cpu|gpu> --apply  # load every (model, drafter) pair
```

Opens every distinct `(model, drafter)` pair in the derived scope once to `/health` at small context (`--no-warmup`, no requests) before any benchmark window, then stops captured PIDs cleanly.

## Step 4 — Lean Gate (Speed + Correctness)

- **Speed:** recipe-to-recipe benchmark across every model in the derived scope vs the outgoing incumbent — each kernel at its own best recipe (never force one kernel through the other's configuration).
- **Correctness:** KLD (`perplexity --kl-divergence --chunks`) and `test-backend-ops` (`TBO`) parity proof against the frozen champion / incumbent.
- **Do NOT:**
  - Gate on bitwise text equality (batch-shape float summation order flips near-tie argmax even on the incumbent).
  - Run hours-long broken `max_tokens: 64` `MMLU-Pro`/`GPQA` sweeps or redundant double `llg` vs `nollg` builds when KLD + `test-grammar-llguidance` + single-arm comparison against the frozen champion already prove parity.

## Step 5 — Ratification Package

Record each gate result against the commit it ran on, then prove the package describes the champion tip:

```bash
python3 /workspace/scripts/kernel/champion.py receipt --gate gpu-gate --status pass --evidence <receipt.json>
python3 /workspace/scripts/kernel/champion.py receipt --gate cpu-gate --status pass --evidence <receipt.json>
python3 /workspace/scripts/kernel/champion.py receipt --gate no-regression --status pass --evidence <lean-gate.json>
python3 /workspace/scripts/kernel/champion.py verify --commit <candidate-sha>   # must exit 0
```

`verify` refuses a commit that is not the champion tip and any required gate without a pass receipt
AT that commit. Do not emit the package while it refuses.

Emit **ONE** self-contained ratification JSON artifact containing:
- Store paths, `SHA256SUMS`, `--version` / source commit identity
- Derived scope
- All gate verdicts and receipts (`preflight`, `check_hip_kernel_resources`, unit tests + `CH-24`, `loadcheck`, speed, KLD/`TBO`)
- `CH-17` drafter selection summary per role
- Serving config path + `sha256` (`docs/reference/kernel-manifests/serving-configs/<champion>.serving-config.json`)
- Full 3-step rewind command

`scripts/package.sh` and `scripts/champion/serving_config/validate_serving_config.py` are optional while serving-config schemas evolve from `servers` to `served_profiles`; emit the self-contained ratification JSON directly if `validate_serving_config.py` lags:

```bash
scripts/package.sh --candidate <sha> --out <pkg.json> --evidence <dir> \
  --serving-config docs/reference/kernel-manifests/serving-configs/<champion>.serving-config.json
```

## Step 6 — Operator Sign-Off

Stop. Production freeze/cutover is the single human trust boundary. Present the ratification package; do not move production symlinks, cut the frozen branch, or edit verifiers without operator approval.

## Step 7 — Freeze (Operator-Authorized)

1. Cut the release branch at the candidate commit and check out the frozen tree to it (permission classifier gating writes to the frozen clone is expected — surface it rather than routing around it).
2. Bake the agent-file overlay (`docs/reference/agent-config/llama-tree-overlay/`).
3. Update cutover manifests, `scripts/session/verify_llama_cpp.sh` constants, and the `CLAUDE.md` freeze block.
4. Repoint `/mnt/raid0/llm/kernels/production/{cpu,gpu}` to the sealed candidate `bin` directories.

## Step 8 — Serving Config Promotion & Stack Change

1. **Promote validated serving configs into live production (mandatory — never leave them only in `docs/reference/kernel-manifests/serving-configs/` or an opt-in `EPYC_KERNEL_PROFILE`):**
   - Diff the candidate's `<champion>.serving-config.json` (both CPU & GPU) against `epyc-inference-research/orchestration/model_registry.yaml` (`server_mode.<role>.recipe.env`, flags, throughput priors, and `drafter_selection`) for every role in the derived scope.
   - Promote every verified default-safe / approved optimization (e.g., lossless KV layout, approved per-role `GGML_*` / `LLAMA_*` env knobs, `GGML_NOHUGEPAGE_PROCESS` per-surface rules, updated drafter params) directly into `server_mode.<role>.recipe.env` so `stack_env.py::build_launch_env()` applies them on every production launch without requiring `EPYC_KERNEL_PROFILE`.
   - Smoke-verify any newly promoted opt-in env knob against the exact production `(model, drafter, --kv-unified, -ctk/-ctv)` shape before committing.
   - Add the frozen `v<N>` profile under `champion_kernel_profiles.profiles` pointing at `/mnt/raid0/llm/kernels/production/{cpu,gpu}` and validate the master registry (`validate_model_registry.py` `0 error(s)`).
2. **Compose [`stack-change`](../stack-change/SKILL.md) phases 7–8; do not re-implement them:**

```bash
cd /mnt/raid0/llm/epyc-orchestrator
uv run python scripts/registry/stack_change_pipeline.py update --numa-mode <declared>
uv run python scripts/registry/stack_change_pipeline.py check --run-promotion-gate
```

- **Never** run `python -m src.registry.stack_priors` or a `numa_mode`-blind wrapper (production declares `numa_mode: both`).
- Apply signed serving-config registry updates in the master registry (`epyc-inference-research/orchestration/model_registry.yaml`, which compiles into the lean orchestrator registry). If the promotion also changes which models serve, run `stack-change` from phase 0.

## Step 9 — Post-Promotion Proof

- Run `scripts/verify_serving.sh` to verify every server's `argv[0]` resolves into the store, `/proc/<pid>/maps` loads `libggml*` only from the store (critical because `llama.cpp` `dlopen`s `libggml-hip.so`), and per-port `/health` + live inference pass.
- Carry the champion's last measured standing forward as `loop-memory/production-baseline.<sha>.json` before setting aside old receipts.
- Complete the marker sweep and reseed the champion off the newly frozen kernel:
  `python3 /workspace/scripts/kernel/champion.py adopt production-consolidated-v<N>` (the one legal
  non-fast-forward: the old champion is contained in the new production state).

## Never

- Report a store repoint alone as a completed promotion, or leave validated champion serving configs behind in `serving-configs/` / opt-in profiles instead of promoting them into `model_registry.yaml` `server_mode.<role>.recipe.env`.
- Promote a partial `--target` build or trust an un-derived scope count.
- Bench before `loadcheck.sh --apply` passes over the derived scope.
- Skip `stack_change_pipeline.py` or use `python -m src.registry.stack_priors`.
- Gate on text equality or fold any branch on the `NO-FOLD List`.
