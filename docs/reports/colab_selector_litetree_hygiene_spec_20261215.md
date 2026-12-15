### COLAB-SELECTOR-FIT-1: hygiene and offline comparator addendum

Keep the dflash.cpp top-16 rank-256 chain selector as the primary arm. Add the LiteTree 2-gram plus Gumbel-hedge tree-scoring comparator to offline held-out replay within the existing job envelope: **0 added Colab G4-h**, no additional job. Fit bigram statistics on training groups only; select and score both arms on the same held-out rounds.

Use SWA on epoch-end weights starting at epoch 2 (one-based); assign wide/shared parameters learning rate 6e-5 and head/adapter parameters 3e-4. Split by salted SHA-256 prompt-group key, assert no group overlap, and retain the salt and split manifest. Bound encoded replay records to 65,000 bytes per step with total byte accounting. Require at least 99.9% deterministic replay match as a diagnostic; the existing pre-fit exact live accepted-count parity requirement remains mandatory and stricter.

Report held-out mean accepted tokens per round (tau_B), paired delta versus the primary, scoring latency and sample count. Consider a C++ TreeHead port only if held-out delta tau_B >= +0.15 tokens/round **and** scoring latency <= 0.5 ms, using representative traces and relevant target implementation/hardware. Preserve existing local acceptance, decode, prefill and KLD gates. Synthetic results and Python timings do not establish this port gate.

Offline synthetic dry run: see `docs/reports/colab_selector_litetree_hygiene_20261215.json`. Its synthetic threshold outcome is HOLD; it is a plumbing check, not an estimate of real model performance. The Python harness provides reference primitives and proxies; integration into the actual trainer and replay of real captured traces remain required before fitting or any port decision.
