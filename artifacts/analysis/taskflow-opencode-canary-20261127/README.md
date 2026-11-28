# Historical OpenCode canary driver

This directory preserves the OpenCode-derived driver and tests used for the November 27 A3B, 27B and Q38FN evidence. Their bytes and relative layout match evidence commit `06b010e1361768b7d1d65b83cb4428df28a0d1c3`. Run the archived offline regression from this directory with `python3 -m pytest -q tests/coordination/test_taskflow_opencode_derived.py`. Historical commands in the driver README use this directory as their repository root.

Normal local work uses [Taskflow dispatch](../../../docs/design/taskflow-dispatcher.md#local-dispatch-through-stock-opencode), including the persistent preservation default and isolated acceptance checks. The audit reports and their artifact manifests remain at their published paths. [A3B audit](../../../docs/reports/a3b-full-tools-canary-20261127.md) · [27B and Q38FN audit](../../../docs/reports/27b-q38fn-full-tools-repeat-20261127.md)
