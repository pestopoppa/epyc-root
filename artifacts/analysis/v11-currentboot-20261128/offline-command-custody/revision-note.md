# Offline command custody revision

The original `run_and_reap.py` SHA-256 was
`79c00b64d480853ccac81a1331ae1bf54613b0d8ca8a9dd9ac171adc8490d6c9`.
The revision records `started_utc` immediately before launch preparation,
`ended_utc` after the final `ECHILD`, and `elapsed_monotonic_ns` across that
interval. The wrapper writes and publishes the receipt after the interval.
Use wrapper exit to confirm that receipt I/O has also finished.

Use this wrapper for offline publisher rehearsals and Git work. Its subprocess
closes extra file descriptors, so native jobs that require inherited lease
descriptors need their native launcher. The wrapper sends no signals and
imposes no timeout. Its receipt covers the wrapper's child tree through
`ECHILD`. Work delegated to an external daemon by RPC stays outside that
process tree. An interrupted wrapper may leave no receipt.

2026-11-29: added a pytest bridge to the existing detached-grandchild assertions after the repository collectability hook correctly rejected the archive as a self-runner with zero collected tests. CLI fixture behavior and wrapper source are unchanged.
