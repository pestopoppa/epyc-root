#!/usr/bin/python3
import json
from pathlib import Path
import sys
try:
    result = json.loads((Path(__file__).parent / "out/RESULT.json").read_text())
    completed = result["complete"] is True and result["verdict"] == "EXACT_AA_CHARACTERIZED"
except (OSError, ValueError, KeyError):
    completed = False
sys.exit(0 if completed else 1)
