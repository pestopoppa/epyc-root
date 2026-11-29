# CPU profiling diagnostic build, not qualification

Exact unchanged5b1b1b733 source; sole configure feature difference GGML_CPU_PROF OFF→ON in a new store. Full CPU tools, five controls, five linkage checks and artifact hashes passed. Build97.1s, all descendants retired03:30:29.776Z and q2 released. Original selected store is unchanged. No model or profiling run occurred.

Runtime flags test presence: leave GGML_CPU_PROF and all related variables unset for OFF; setting0 also enables. EVAL accumulates named node/graph monotonic deltas and flushes at normal exit, with a1GiB buffer ceiling and explicit truncation. Node keys can alias shapes; generic intermediates and target/draft ownership remain unknown unless joined to actual source/phase evidence. This build is a diagnostic instrument, not a qualified replacement. Compare stock plain, diagnostic OFF and diagnostic ON before using its timing. Avoid simultaneous perf in the primary node-timer arm.

Next: campaign owner finishes unchanged joint quality, then binds an explicit reviewed tuned recipe for shallow/deep attribution; source owner closes any remaining node identity gaps before claiming exclusive time.
