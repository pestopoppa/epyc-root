# Stock OpenCode profile

Ordinary local Taskflow dispatch uses the pinned OpenCode 2.2.5 Build agent
and stock tools in a private Docker container. The caller owns task selection,
model serving, verification, and application of an accepted candidate.

Install the verified executable and CPython 3.12 bundle using
`python -m taskflow.harness.opencode_derived.assets` with
`PYTHONPATH=scripts/coordination`. The pinned image must already be available
to the local Docker daemon. The default CPU and memory locality are q0–q2.
The worker uses the intersection of `TASKFLOW_SANDBOX_CPUS` and the calling
process's allowed CPUs. Set `TASKFLOW_SANDBOX_MEMS` when the caller uses a
different approved memory placement.

The model bridge forwards chat completions to the caller's explicit HTTP
loopback port. Docker has no external network interface, and requests that
would ask the native server to fetch or read external media are refused.
The stock tool catalog is retained. In particular, web tools remain available
to surface connectivity feedback. The transport leaves primary sampling to
the endpoint unless the packet supplies sampling values, and meters side and
primary requests together. Its transcript records the configured model alias.
Native server build and template identity remain the caller's responsibility.

Each dispatch stages tracked source and declared read-only inputs into a private
checkout. Only a scope-checked patch enters the caller's lane. The verifier
uses a fresh container without the model bridge, with independent check
programs mounted read-only when required. The run directory retains the stock
session export, wire ledger, container settings, questions, and candidate
patch when applicable.

After a hard stop, the adapter can retain an in-scope regular-file delta in
`quarantine/partial.patch` once the sandbox has stopped. The terminal worker
receipt binds the evidence to the input commit, staged checkout, stop state,
budget and patch digest. Quarantine stays private and leaves the dispatcher
lane untouched. Ordinary candidate publication and continuation still require
a completed worker. Out-of-scope or unstable snapshots produce no patch.

A single controller-authorized correction can continue the same stock session
after tests reject a partial candidate. The worker receipt, prompt, export,
database, and exact candidate bytes must agree with the saved checkpoint and
the controller's commit. The correction sends the verifier diagnostic to that
session. Its usage and tool-event receipt counts only the new turn history.
