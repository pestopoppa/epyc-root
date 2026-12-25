# W-29 Operator Patch Packet — `coordination/session-bus/human_only_paths.yaml`

Date: 2026-12-25. Status: READY FOR HUMAN APPLY (Round-1 operator approval recorded in `handoffs/active/autopilot-program.md`).
Trust-boundary compliance: `coordination/session-bus/human_only_paths.yaml` and `human_only_paths.sha256` are strictly human-amendment-only (`scripts/hooks/check_trust_boundary_edit.sh`); S3 intentionally did NOT bypass the trust boundary or rewrite the pin directly.

## Exact Amendment

Replace the stale conceptual line in `coordination/session-bus/human_only_paths.yaml`:

```diff
 conceptual:
   - "eval tower / scoring semantics (spread across scorers and harnesses)"
-  - "safety gates"
+  - "safety gates (partially enforced: agent-typed execution of a derived copy IS enforced by scripts/hooks/check_operator_apply_copy.sh; daemon, cron, and subprocess execution remain OS-level-only via separate uid or read-only bind mount)"
   - "host reboots and kernel/boot configuration"
```

## One-Command Operator Apply & Pin Refresh

```bash
cd /mnt/raid0/llm/epyc-root && python3 - <<'PY'
from pathlib import Path
p = Path("coordination/session-bus/human_only_paths.yaml")
s = p.read_text(encoding="utf-8")
old = '  - "safety gates"\n'
new = '  - "safety gates (partially enforced: agent-typed execution of a derived copy IS enforced by scripts/hooks/check_operator_apply_copy.sh; daemon, cron, and subprocess execution remain OS-level-only via separate uid or read-only bind mount)"\n'
assert s.count(old) == 1
p.write_text(s.replace(old, new, 1), encoding="utf-8")
PY
sha256sum coordination/session-bus/human_only_paths.yaml | awk '{print $1}' > coordination/session-bus/human_only_paths.sha256
python3 scripts/coordination/session_bus.py validate
```
