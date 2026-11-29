# C22 paired-baseline attribution audit

The original job divides the traced family interval union by traced wall's lower endpoint. That describes the traced timeline. A larger traced denominator can drive the fraction below one-sixth even if the candidate can remove at least one-sixth of the plain baseline wall. Neither tracing wall inflation nor host/queue delay bounds the change in an individual kernel family. The original result, including its original verdict, remains native evidence with that narrower estimand.

Run this separate audit only after the timing owner confirms the native row is terminal and releases the host. It reads the original terminal result, frozen plan and approved declaration, input proof, and the compact plain, traced and analysis JSON receipts. It reads no profiler CSV or model files, launches nothing, and writes only stdout. It refuses wrong receipt identity and preserves incomplete/invalid panels.

```sh
python3 -B audit.py /absolute/path/to/c22-attribution
```

For one request, the plain baseline is the recorded API phase wall, `prompt_ms` for cold prefill and `predicted_ms` for warm decode. It is not the enclosing HTTP wall. For a group, the API phase durations give per-request costs, and concurrent requests share elapsed time. For request i, let aᵢ and bᵢ be its monotonic HTTP start/end and dᵢ its measured API phase duration. Conditional on the phase being wholly inside its HTTP interval, the shared makespan lies between

- Lower bound `max(maxᵢ dᵢ, maxᵢ(aᵢ+dᵢ) − minᵢ(bᵢ−dᵢ))`.
- Upper bound `maxᵢ bᵢ − minᵢ aᵢ`.

These limits do not assert where each phase starts, disambiguate the grouped physical forward count, or imply that all submitted slots decoded simultaneously. The audit preserves native observed concurrency and checks matched prompt, generated tokens and cache/acceptance counts before conditioning on either traced wall or candidate time.

For traced family union U and plain makespan interval [L,H], the interval [U/H,U/L] is a proxy. The same applies to the traced GPU-busy union over plain elapsed time. Neither reports an unprofiled GPU measurement. The traced kernel union can grow or shrink because of queue overlap, wrapper delays, changed graph/launch behavior, event boundaries and the profiler. A traced/plain wall ratio cannot be reused as a correction factor for any particular family. A summed kernel time is also not a shared makespan, even when every dispatch is assigned to the right family. Family time is only an elimination ceiling within the valid trace's own window and route scope.

If independent evidence were to bound plain eligible work by `A×U+M`, where A is a baseline/traced family-time multiplier and M is an upper bound on missed or unassigned baseline work, then `(A×U+M)/L < 1/6` would support a negative closure for that exact workload. The audit prints the break-even A with M=0, the remaining M budget with A=1, and illustrative multipliers. These are sensitivity calculations. They are not assumptions granted by the trace. U=0 still requires independent membership/coverage evidence before assigning a negative closure. Values above one or a large tracer-inflation proxy only flag incompatible arithmetic regimes. Weak arithmetic assumptions, trace incompleteness, ambiguous converter dependencies, and unknown overlap remain UNKNOWN for a plain-baseline threshold decision.

Retain separate eligibility for RF7, I8PC and residual V5I families, and the staging-path prefill accounting. Even a baseline ratio established above one-sixth would support only attribution or a ceiling. A candidate must independently deliver sufficient kernel acceleration, keep emitted work and quality matched, and pass its served timing gate.

The model-free fixture suite covers the solo denominator, concurrent phase-overlap enclosure, threshold-crossing sensitivity, and invalid timing refusal. It was prepared source-only and has not been run. After the quiet release, run `python3 -B -m unittest test_audit.py` from this directory.
