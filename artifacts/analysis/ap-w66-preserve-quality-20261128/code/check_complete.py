"""Report completion only for the full attributable matched pair."""
import json
from pathlib import Path
import sys

home = Path(__file__).resolve().parent
out = home / "out" / sys.argv[1] / "run"
try:
    result = json.loads((out / "RESULT.json").read_text())
    cleanup = json.loads((out / "cleanup.json").read_text())
except (FileNotFoundError, json.JSONDecodeError):
    raise SystemExit(1)
good = (
    result["status"] == "awaiting_blind_substantive_review"
    and len(result["completed_arms"]) == 2 and len(result["pairs"]) == 1
    and result["pairs"][0]["first_request_identity_except_preservation"]
    and not cleanup["exists_after"] and not cleanup["kfd_after"]
)
raise SystemExit(0 if good else 1)
