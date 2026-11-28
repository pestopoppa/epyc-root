"""Controller-owned entry point for the TU-GR-1 validator inside the check sandbox."""

from __future__ import annotations

import re
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] != "TU-GR-1":
        return 2

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import tu_grader_isolation

    acceptance = re.sub(r"^(?:bash\s+)?\S*/orch-py\.sh(?=\s|$)", "python3", sys.argv[2])
    diagnostic = tu_grader_isolation.validate(Path.cwd(), acceptance, 60)
    if diagnostic:
        print(diagnostic)
        return 1
    print("TU-GR-1 isolation contract passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
