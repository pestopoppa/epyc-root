# FTZ readiness r1 custody refusal

Native PID1873228 returned0 with terminal-complete, expected QKV dispatch and all independent FTZ/default/fullpair checks passing. Controller failed immediate KFD-empty checks and retained FAIL; it did not record the nonempty IDs at that instant. PIDabsent/KFDempty verified later, which does not prove which client was present during refusal. No FFN search or accepted timing. A separate r2 repairs bounded, captured-owner-only teardown observation and preserves this failure.

Next: kernel owner reviews/tests r2 drain proof before fresh readiness.
