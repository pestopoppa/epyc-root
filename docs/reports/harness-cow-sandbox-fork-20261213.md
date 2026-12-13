# HARNESS-COW-SANDBOX-FORK-1 — 2026-12-13

Recommendation: **DROP for this host / do not integrate**. The requested executable CoW fork is not implemented or validated. The committed-to-worktree artifact is only a fail-closed capability gate; it always refuses candidate execution, even if user namespaces are available. Overlay alone does not prevent absolute-path or symlink writes outside the merged directory; safe execution needs an independently enforced filesystem boundary and validation on a capable host.

## Host evidence

- Linux 6.14.0-37-generic x86_64; benchmark affinity CPUs 20–23; HIP_VISIBLE_DEVICES=-1 and nice 19.
- `unshare -Urm true`: exit 1, `unshare: write failed /proc/self/uid_map: Operation not permitted` (EPERM). Userns + overlay cannot reach mount; no timing claimed.
- Direct `mount -t overlay` in disposable temporary directories: exit 32, `must be superuser to use mount`; mount utility did not report a numeric errno. No mount was created. `unshare -Urm mount ...` fails at UID mapping as above.
- `os.memfd_create`: success. `bwrap` not found; no timing claimed.
- Git worktree available. A scratch git repository with 500 Python files (~0.95 MB) was initialized, committed, and removed in a temporary directory. Ten paired add detached worktree + replace one file + force remove runs, milliseconds: 16.92, 17.40, 16.06, 17.85, 21.97, 24.61, 25.10, 21.98, 22.59, 18.47. Median 20.22 ms, mean 20.30 ms. The commit was exclusively within the ephemeral benchmark fixture, not the project worktree. No live server or GPU was used.

## Artifacts and validation

- `src/repl_environment/cow_fork.py`: structured memfd/userns probe and always-refusing context manager. No overlay mount, memfd payload execution, path containment, or candidate mutation implementation; not re-exported or integrated.
- `tests/unit/test_cow_sandbox_fork.py`: four tests exercise refusal, unchanged base, EPERM reporting, successful-userns refusal, and memfd failure. Requested execution, traversal, symlink, and teardown tests remain outstanding because no executable fork exists.
- Targeted pytest (new tests, SEC-EXEC sandbox, BEP-5 sandbox): 65 passed, 1 deprecation warning. Ruff check on both added files passed. Initial concurrent Ruff run created a cache detected by the test checkout-write guard; it was removed and tests rerun successfully with Ruff cache disabled.
- Full `make gates` not run: it performs reindexing and other operations beyond the explicitly allowed file scope; targeted checks above ran with the requested CPU/GPU constraints.
- Requested research source `/workspace/research/deep-dives/intake-20261213-dec13/d05-magnitude-and-gcpu.md` does not exist in this environment, so it was not read.

Next step if pursued: provide the research note and a host permitting unprivileged user namespaces and overlayfs, implement and independently verify filesystem confinement for arbitrary child processes, then run all requested isolation, escape, lifecycle and paired benchmark tests. Do not treat the current placeholder as a sandbox.
