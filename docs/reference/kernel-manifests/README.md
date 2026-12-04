# Kernel release manifests

A manifest is the running ledger of one next-production kernel set: one table, one row per feature, keep, fix, model-support or test-harness item that the champion carries, may carry, or has excluded. Current manifests: [`llama-v11-manifest.md`](llama-v11-manifest.md) (**`production-consolidated-v11` PROMOTED `2026-12-03` @ `32a68f07aa52a7ece99bcccd365119071bb7feea` / `b10944`, `-DLLAMA_LLGUIDANCE=ON`**, unified merge of `C27-r20-GPU` `48b191b4c` + `C27-r7-cpu-final` `d8e3ccea4`; `v10` `ffc1bac82` archived) and [`speech-v2-manifest.md`](speech-v2-manifest.md) (`production-speech-v2`: whisper.cpp + qwentts.cpp).

The [provisional C23 experimental base](llama-c23-candidate-base.md) pins the published source, CPU and HIP builds, selected Q38FN qualification recipe, and ledger for stacking further tested changes. C22 remains the ratified AutoKernel champion. [C22 ratification](../../../artifacts/operator/ratify_c22_champion_20261126.json)

## Rules (operator directive 2026-10-20)

1. **Fold only into champions.** Features and performance improvements are folded into a champion branch; nothing is promoted to production piecemeal. The next production kernel upgrade must be significant.
2. **Same-commit update.** Every fold, keep, exclusion, rebase, branch push or deletion, and owner change edits the affected manifest row in the same commit. A row never leaves the table; a superseded row points at its successor.
3. **Evidence discipline.** Gains are copied from the cited artifact, never recomputed or invented. A per-keep AutoKernel percentage is a 5-pair screening number, not a marginal or additive effect (aggregate CH-16).
4. **Presence gate = promotion gate.** Each row names the gate that proves it is still in a candidate (ancestry/`git cherry`, an op test, a `strings` probe, a bench cell). A promotion candidate must pass the presence gate of EVERY row whose status is `in champion`, and every `pending fold` row must be folded, excluded with a reason, or deferred explicitly before the freeze. A row with no gate is a defect.
5. **At-risk check.** Before a promotion, list rows that are kept but unfolded, local-only (not on the `fork` remote), on a stale base, or owned by a gone session, and resolve each.

## NO-FOLD List (Hard Exclusions)

Before folding any branch or commit into a promotion candidate or champion, verify against the hard-exclusion no-fold list:

1. **`feature/tree-draft-v6`**: Must not fold. The champion carries a later contradicting decision.
2. **`inf70/sync17-fix2` (@ `2516c9807`) and `inf70/retest1-fix1`**: Must not fold as-is. `GGML_SCALE_SPLIT` and `GGML_SOLO_YIELD_ROWCOL` default ON are the -2.136% regression and must be flipped OFF first; `retest1-fix1` is a measurement instrument, not a lever.

## Champion branch and gate receipts (2026-12-04)

The champion candidate is the tip of ONE stable branch, `champion/llama-cpp`, in the shared
llama.cpp git dir. It is advanced by merging into it, or by
`scripts/kernel/champion.py adopt <branch>` for a unify branch that already contains it. Dated
unify branches (`experimental/v12-unified-…`) are lanes until adopted; the Kernel R&D dashboard
(`/loop`) lists them as "ahead of the champion" and reads everything else live from that branch.

Gate results and measured cells are commit-bound receipts in `data/champion/receipts/`, written by
`champion.py receipt` / `champion.py cell`. A gate counts only at the exact commit the champion
points at, so any advance resets the gates without anyone editing a status file.
`champion.py verify` is the promotion preflight. Policy (branch name, gate list):
`dashboard/data/champion_policy.json`.

## Champion serving config (operator directive 2026-11-24)

The [v11 A3B candidate evidence and worker gates](../../reports/v11-performance-closeout.md) track model-specific trials before the promotion package binds a serving role.

From C22 on, each champion ships a serving-config artifact next to its manifest, at
`docs/reference/kernel-manifests/serving-configs/<champion>.serving-config.json`. For each served model and
role it carries:

- **optimal**: the fastest screened serving config (server argv deltas, np, b/ub, KV, ctx checkpoints,
  cache-ram, drafter and draft window, sampling defaults where the role allows them to move);
- **tradeoffs**: a table of throughput vs latency vs temperature/acceptance vs memory, so a change such
  as a temperature move is an informed one;
- **alternates**: 2-3 named configs, for example `latency`, `throughput` and `low-temperature` (T 0..0.6; operator 2026-11-24: no high-temperature testing, T > 1.0);
- **provenance** on every entry: the row id, RESULT.json path and sha256, and the store it ran on.

Validation (`scripts/champion/serving_config/validate_serving_config.py`; both programmatic callers, `package.sh`
and the orchestrator's `serving_config_registry.py`, run it with `strict_files=True`, so a missing RESULT.json or
a sha mismatch fails the package): an `argv_delta` row for a value-taking flag must carry a typed `value`
(`|` and whitespace are rejected; only a known bare switch omits it); `np`, `ctx_checkpoints` and `cache_ram_mib`
are compared against the server's `registry_runtime` snapshot, like the `serving_shape` fields, and a difference
needs its delta flag; throughput numbers derived from a row's own aggregate are labelled `DERIVED` in
`throughput_basis`.

At production promotion the package writes the registry `serving_shape` and its alternates from this
artifact. That registry write is a stack change bundled into the kernel promotion, under the same single
operator signature. Implementation: CHAMPION-SERVING-CONFIG-1 and PROMOTION-REGISTRY-SERVING-1 in
`handoffs/active/kernel-champion-and-promotion.md`.

Production trees stay frozen; the manifests are read-only analysis documents and never authorize a build or a branch switch in a frozen tree.
