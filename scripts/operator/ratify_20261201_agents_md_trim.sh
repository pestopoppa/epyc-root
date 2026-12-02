#!/bin/bash
set -euo pipefail
# Operator ratifier: replace CLAUDE.md (AGENTS.md is a symlink to it) with the trimmed,
# reordered version in scripts/operator/payloads/AGENTS.trimmed-20261201.md.
#
# Why: Antigravity/Gemini loads only the first 24,000 bytes of AGENTS.md; the file was
# 26,587 bytes, so its tail was invisible to that harness. The trimmed file is under
# 24,000 bytes with the most important rules first, and adds a short token-economy
# section (docs/reports/coordination/session-efficiency-review-20261201.md).
#
# The payload is pinned by SHA-256 below: if it is edited after this script was
# reviewed, --apply refuses.
#
# Usage:
#   bash scripts/operator/ratify_20261201_agents_md_trim.sh --dry-run
#   RATIFY_OPERATOR="<name>" bash scripts/operator/ratify_20261201_agents_md_trim.sh --apply --attest RATIFY-20261201-AGENTS-TRIM
#
# ratify-targets: CLAUDE.md

PAYLOAD_SHA256="cfa9b007171959e16491e7b56e75dd5376cba2d3daab0fcfa917ea6dfe0e833b"
MAX_BYTES=24000

MODE="dry-run"
ATTEST=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) MODE="dry-run"; shift ;;
    --apply)   MODE="apply"; shift ;;
    --attest)  ATTEST="$2"; shift 2 ;;
    *) echo "Unknown arg: $1" >&2; exit 2 ;;
  esac
done

ROOT="/workspace"
RID="RATIFY-20261201-AGENTS-TRIM"
PAYLOAD="$ROOT/scripts/operator/payloads/AGENTS.trimmed-20261201.md"
RECEIPT="$ROOT/artifacts/operator/ratify_20261201_agents_md_trim.json"

actual_sha="$(sha256sum "$PAYLOAD" | awk '{print $1}')"
if [[ "$actual_sha" != "$PAYLOAD_SHA256" ]]; then
  echo "REFUSED: payload sha256 $actual_sha does not match the pinned $PAYLOAD_SHA256" >&2
  exit 1
fi
payload_bytes="$(wc -c < "$PAYLOAD")"
if (( payload_bytes > MAX_BYTES )); then
  echo "REFUSED: payload is $payload_bytes bytes, over the $MAX_BYTES-byte harness limit" >&2
  exit 1
fi

if [[ "$MODE" == "apply" ]]; then
  if [[ "$ATTEST" != "$RID" ]]; then
    echo "REFUSED: --apply requires --attest $RID" >&2
    exit 1
  fi
  if [[ -z "${RATIFY_OPERATOR:-}" ]]; then
    echo "REFUSED: set RATIFY_OPERATOR=\"<your-name>\" before --apply" >&2
    exit 1
  fi
  # Pre-state must be clean HEAD so the receipt carries the exact diff.
  git -C "$ROOT" checkout HEAD -- CLAUDE.md
  # shellcheck source=/dev/null
  source "$ROOT/scripts/operator/lib/ratify_receipt.sh"
  receipt_capture CLAUDE.md
fi

python3 - "$MODE" "$ROOT" "$PAYLOAD" "$RECEIPT" "${RATIFY_OPERATOR:-dry-run}" "$RID" <<'PY'
import datetime, hashlib, json, pathlib, subprocess, sys

mode, root_s, payload_s, receipt_s, operator, rid = sys.argv[1:]
path = pathlib.Path(root_s) / "CLAUDE.md"
new = pathlib.Path(payload_s).read_text(encoding="utf-8")
# Dry-run previews against committed HEAD.
if mode == "dry-run":
    orig = subprocess.run(["git", "-C", root_s, "show", "HEAD:CLAUDE.md"],
                          check=True, capture_output=True, text=True).stdout
else:
    orig = path.read_text(encoding="utf-8")
if new == orig:
    status = "already-present"
else:
    status = "would-apply" if mode == "dry-run" else "applied"
    if mode == "apply":
        path.write_text(new, encoding="utf-8")
payload = {
    "schema": "epyc.operator_ratification.v1",
    "id": rid,
    "mode": mode,
    "operator": operator,
    "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "targets": {"claude_md": {
        "path": str(path),
        "status": status,
        "before_sha256": hashlib.sha256(orig.encode("utf-8")).hexdigest(),
        "after_sha256": hashlib.sha256(new.encode("utf-8")).hexdigest(),
        "before_bytes": len(orig.encode("utf-8")),
        "after_bytes": len(new.encode("utf-8")),
    }},
}
if mode == "apply":
    receipt = pathlib.Path(receipt_s)
    receipt.parent.mkdir(parents=True, exist_ok=True)
    receipt.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote decision record: {receipt}")
print(json.dumps(payload, indent=2))
PY

if [[ "$MODE" == "apply" ]]; then
  RATIFY_NO_EVIDENCE_REASON="Editorial trim and reorder so every harness loads the whole file; token-economy rules cite docs/reports/coordination/session-efficiency-review-20261201.md" \
  RATIFY_VALIDATION="python3 scripts/handoffs/index_state.py --check" \
  receipt_emit "$RID" "RESET-20261129-HUMAN-ONLY" \
    --script "scripts/operator/ratify_20261201_agents_md_trim.sh" \
    --anchor "## Token economy — cost is context size × turn count" \
    --anchor "## 2026-11-29 Reset Directive (Authoritative Override)" \
    --out "$ROOT/artifacts/operator/ratify_20261201_agents_md_trim.receipt.json"
  echo
  echo "Commit (the file list on the commit itself matters in this shared checkout):"
  echo "  git add -N -- scripts/operator/ratify_20261201_agents_md_trim.sh scripts/operator/payloads/AGENTS.trimmed-20261201.md artifacts/operator/ratify_20261201_agents_md_trim.json artifacts/operator/ratify_20261201_agents_md_trim.receipt.json"
  echo "  git commit -m \"RATIFIED: $RID — trim AGENTS.md under 24 KB, add token-economy rules\" -m \"Operator-Ratified: yes\" -- CLAUDE.md scripts/operator/ratify_20261201_agents_md_trim.sh scripts/operator/payloads/AGENTS.trimmed-20261201.md artifacts/operator/ratify_20261201_agents_md_trim.json artifacts/operator/ratify_20261201_agents_md_trim.receipt.json"
fi
