# Cross-Campaign Build, Lock, and Clone-Backup Rules

Durable home for the three cross-campaign operational rules codified from the 2026-09-07/08 wrap-up sweep (`WRAP-6`, absorbing `BACKUP-1`). These rules apply across every campaign and repository on this host.

## 1. Digest the OBJECTS (`.o`), never the linked `.so`

- **Rule:** When proving source-to-artifact build equivalence or comparing compiled outputs across independent builds of the same commit, digest the compiled object files (`.o`), not the linked shared library (`.so`).
- **Why:** On this host the compiler is byte-reproducible (`0` of `379` objects differed across builds of the same commit), whereas the linker is not (one commit produced four distinct `libggml-hip.so` SHA-256 digests due to layout/build-id/string-pool ordering).
- **Practice:**
  - Compare `.o` digests directly when checking compiler reproducibility.
  - For linked store images (`.so`), use `epyc-inference-research/scripts/kernel_rnd/fold_gate/fold_gate.py` / `libcmp.py`, which normalize build-ids, build-root paths, and linker layout differences rather than comparing raw `.so` digests.
  - See also `agents/shared/MEASUREMENT_POLICY.md` and `repos/epyc-inference-research/scripts/kernel_rnd/fold_gate/README.md`.

## 2. Queue, never poll for bench regions (`region-lock run`)

- **Rule:** Acquire compute/build exclusivity by blocking in `region-lock run`'s fair queue (`--timeout-s 0`), never by polling `region-lock` status in a retry loop.
- **Why:** A poller can starve indefinitely behind an active holder that releases a region and immediately re-acquires it under a new tag (observed in live campaigns). `region-lock run` registers a FIFO waiter ticket so queued work advances in turn without starvation or LLM/CPU polling churn.
- **Practice:**
  - Use `/workspace/repos/epyc-orchestrator/scripts/region-lock run --cpu-list <list> --role <role> --timeout-s 0 -- <command>` (for builds, use `epyc-inference-research/scripts/lib/build_locked.sh`).
  - Never wrap a tool that acquires its own `region-lock` claim inside an outer `region-lock run`, and never poll in a shell/agent loop waiting for a region to read `free`.

## 3. Ref coverage for clone backups (`git bundle --all` + ref count check)

- **Rule:** A backup of a git clone MUST use `git bundle create <backup.bundle> --all` and verify ref coverage against `git for-each-ref | wc -l`. Never rely on `--branches` alone.
- **Why:** `--branches` omits tags, remote-tracking refs, stashes, and custom/rescue refs. On 2026-09-08, deleting `ak-loop-tree` threatened 31 unique refs that existed nowhere else, and an earlier `--branches` bundle missed all 31.
- **Practice:**
  ```bash
  expected_refs=$(git -C "$REPO" for-each-ref | wc -l)
  git -C "$REPO" bundle create "$OUT_BUNDLE" --all
  bundled_refs=$(git bundle list-heads "$OUT_BUNDLE" | wc -l)
  # Check bundled_refs >= expected_refs (note: HEAD may add 1 head entry in list-heads)
  ```
  - Before removing any worktree or clone, also complete the liveness and reference checks in `docs/guides/agent-workflows/cleanup-reference-check.md` and verify any dirty/untracked work or detached `HEAD` state is archived separately (`git bundle` captures refs, not uncommitted working-tree files).
