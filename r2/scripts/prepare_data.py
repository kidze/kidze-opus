"""ROUND 2, organizer only. `dev`: copy bars opening before H (+ funding to H, outside data known by H)
into r2/data/dev. `full`: copy everything up to T into r2/data/full (ONLY after r2/PICKS.md is frozen and committed)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import opus  # noqa: F401,E402

import json  # noqa: E402

from opus.config import DEV_DIR, FULL_DIR, H, ROOT, T_DATA  # noqa: E402
from opus.data import prepare  # noqa: E402

which = sys.argv[1]
if which == "dev":
    man = prepare(DEV_DIR, H)
elif which == "full":
    import subprocess
    def git(*a):
        return subprocess.run(["git", *a], cwd=ROOT.parent, capture_output=True, text=True).stdout.strip()
    if (not (ROOT / "PICKS.md").exists() or git("status", "--porcelain", "r2/PICKS.md", "r2/picks.json")
            or not git("log", "-1", "--format=%H", "--", "r2/PICKS.md")):
        sys.exit("refusing: r2/PICKS.md and r2/picks.json must exist and be committed (freeze the picks first)")
    man = prepare(FULL_DIR, T_DATA)   # the holdout ends at T (SPEC.md), whatever the live store holds later
else:
    sys.exit("usage: prepare_data.py dev|full")
print(json.dumps(man, indent=1))
