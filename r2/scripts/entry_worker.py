"""Run ONE entry in its own process (contestants' helper modules can share names).

Usage: entry_worker.py <entry.py> <dev|full> <out_dir> [scale]
dev : weights on dev data -> <out>/<tag>.dev.weights.parquet (+ .dev.json: timing)
full: weights on full data -> <out>/<tag>.full.weights.parquet, and the dev-consistency proof:
      rows before H must equal the dev-only weights (else the entry read the future).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import opus  # noqa: F401,E402

import json  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from opus.checks import load_entry  # noqa: E402
from opus.config import H  # noqa: E402
from opus.data import load_dev, load_full  # noqa: E402
from opus.engine import align_weights  # noqa: E402


def tag_of(path: Path) -> str:
    return f"{path.parent.name}__{path.stem}"


def main():
    entry, mode, out = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    sys.path.append(str(entry.parent))  # keep the entry's folder importable for lazy imports
    mod = load_entry(entry)
    tag = tag_of(entry)
    bars = load_dev() if mode == "dev" else load_full()
    t = time.time()
    w = align_weights(mod.make_weights(bars), bars)
    secs = time.time() - t
    w.to_parquet(out / f"{tag}.{mode}.weights.parquet")
    info = {"entry": str(entry), "tag": tag, "name": mod.NAME, "description": mod.DESCRIPTION,
            "rebalance": getattr(mod, "REBALANCE", None), "seconds": round(secs, 1), "mode": mode}
    if mode == "full":
        dev_file = out / f"{tag}.dev.weights.parquet"
        dev_w = pd.read_parquet(dev_file) if dev_file.exists() else align_weights(mod.make_weights(load_dev()), load_dev())
        n = int((w.index < H).sum())
        a = w.iloc[:n].to_numpy()
        b = dev_w.reindex(w.index[:n]).to_numpy()
        bad = ~np.isclose(a, b, rtol=1e-9, atol=1e-9, equal_nan=True)
        info["dev_consistency_pass"] = bool(not bad.any())
        if bad.any():
            r, c = np.argwhere(bad)[0]
            info["dev_consistency_first_diff"] = {"time": str(w.index[r]), "coin": w.columns[c],
                                                  "with_holdout": float(a[r, c]), "dev_only": float(b[r, c]),
                                                  "n_diff": int(bad.sum())}
    (out / f"{tag}.{mode}.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info))


if __name__ == "__main__":
    main()
