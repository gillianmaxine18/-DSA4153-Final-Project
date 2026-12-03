from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
TESTS_DIR = ROOT / "tests"

for p in (str(ROOT), str(TESTS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)