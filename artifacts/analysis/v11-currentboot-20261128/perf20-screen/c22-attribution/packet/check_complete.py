#!/usr/bin/python3
"""Recognize verified terminals for this exact diagnostic row."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from terminal import terminal

sys.exit(0 if terminal(ROOT) else 1)
