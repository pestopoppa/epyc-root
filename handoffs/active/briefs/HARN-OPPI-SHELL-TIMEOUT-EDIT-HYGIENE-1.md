---
schema: epyc.brief.v1
id: HARN-OPPI-SHELL-TIMEOUT-EDIT-HYGIENE-1
box_text_sha: t:e22c8c184b44b462
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-orchestrator:src/repl_environment/external_access.py@9e51af06e
- epyc-orchestrator:src/repl_environment/codemode_guards.py@9e51af06e
- epyc-orchestrator:src/tool_output/compress.py@9e51af06e
- epyc-orchestrator:src/api/routes/openai_compat.py@9e51af06e
- epyc-root:research/deep-dives/intake-20261223-dec23/w0e.md
approach: '1) Inspect _run_shell_inner in src/repl_environment/external_access.py and replace its early 8,000-char prefix
  slice with raw-bytes CR progress collapse, full-output spill via src/tool_output/compress.py:bound_tool_output, and bounded
  head+tail preservation using codemode_guards.truncate_middle_output so late tracebacks survive intact. 2) Add deterministic
  unit fixtures for explicitly scoped background service lifetime + foreground SIGINT teardown while keeping broker_v6 cgroup
  no-survivor guarantees unchanged for ordinary commands. 3) Return concise changed-line/path diff summaries from _file_write_safe
  and edit_stage._execute_edit without altering transactional rollback. 4) Build an offline request-history byte inventory
  script for multi-turn thinking/reasoning fields and add cache-key/adapter/speculation identity unit tests derived from Zebra''s
  arithmetic caveats.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_oppi_shell_edit_hygiene.py
new_tests:
- tests/unit/test_oppi_shell_edit_hygiene.py
non_goals:
- Do not weaken broker_v6 cgroup/process-group containment for ordinary commands or replace the existing tool-validation/Wave-CX
  critic paths.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-orchestrator:src/repl_environment/external_access.py@9e51af06e: 4f01e62c0fb02ca90ff60d37a1fb2a3cbfb0b75c
    epyc-orchestrator:src/repl_environment/codemode_guards.py@9e51af06e: ae419e12a2839d512f118995fd73e0a78abe0d3c
    epyc-orchestrator:src/tool_output/compress.py@9e51af06e: a704eca4bfde033feab3e39cbc07083bf8a7713f
    epyc-orchestrator:src/api/routes/openai_compat.py@9e51af06e: 03861315103e7219dbe1301164609c5415c75201
    epyc-root:research/deep-dives/intake-20261223-dec23/w0e.md: 2c64bf65584be706725511b117b69c06fb0acb2f
---
