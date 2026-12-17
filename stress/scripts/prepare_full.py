"""Copy bars + funding (kidze-td store) and the outside-data pack (stress/sealed/ext_raw) up to T into
stress/data/full. Usage: prepare_full.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import opus  # noqa: F401,E402

import json  # noqa: E402

from opus.config import FULL_DIR, T_DATA  # noqa: E402
from opus.data import prepare  # noqa: E402

man = prepare(FULL_DIR, T_DATA)
print(json.dumps({"cut": man["cut"], "coins": {c: {k: v for k, v in d.items() if not k.startswith("sha")}
                                               for c, d in man["coins"].items()},
                  "ext": {k: v["rows"] for k, v in man["ext"].items()}}, indent=1))
