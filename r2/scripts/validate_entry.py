"""Usage: .venv/Scripts/python.exe r2/scripts/validate_entry.py <path/to/strategy.py> [n_cuts]
Runs on DEV data: weight sanity, determinism, look-ahead check, dev scorecard at 1x and 2x cost,
official 20%-drawdown sizing. Writes <strategy>.scorecard.json next to the file."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import opus  # noqa: F401,E402

from opus.checks import validate_entry  # noqa: E402

card = validate_entry(sys.argv[1], n_cuts=int(sys.argv[2]) if len(sys.argv) > 2 else 6)
sys.exit(0 if card["pass"] else 1)
