import json
from pathlib import Path
import sys

p = Path(__file__).resolve().parent / "out/RESULT.json"
sys.exit(0 if p.is_file() and json.loads(p.read_text()).get("complete") is True else 1)
