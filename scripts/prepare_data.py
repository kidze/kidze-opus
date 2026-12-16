"""Organizer only. `dev`: copy bars opening before H (+ funding to H) into data/dev.
`full`: copy everything into data/full (ONLY after PICKS.md is frozen and committed)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import opus  # noqa: F401,E402

import json  # noqa: E402

from opus.config import DEV_DIR, FULL_DIR, H, ROOT  # noqa: E402
from opus.data import prepare  # noqa: E402

which = sys.argv[1]
if which == "dev":
    man = prepare(DEV_DIR, H)
elif which == "full":
    if not (ROOT / "PICKS.md").exists():
        sys.exit("refusing: PICKS.md does not exist (freeze the picks first)")
    man = prepare(FULL_DIR, None)
else:
    sys.exit("usage: prepare_data.py dev|full")
print(json.dumps(man, indent=1))
