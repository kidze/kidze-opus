"""ONE frozen entry through the three holdout windows (own process: contestants' helper modules share names).

Usage: windows_worker.py <entry.py> <tag> <previous_weights.parquet|-> <out_dir>
1. weights on the study's full data (to T), exactly as the entry is frozen (ML entries keep their own
   walk-forward refit calendar: every fit uses only data before it);
2. consistency: on every bar both runs share, the weights must equal those of the round-2 unseal run
   (data to 2026-12-16 21:30) -> proves the extra day and the re-downloaded outside data changed nothing earlier;
3. for each window (6m / 12m / 18m) and size (dev drawdown 15 / 20 / 25%): the size constant is found on
   2020-01-01 -> window start only, then the account starts fresh at the window start and runs to T.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # stress
sys.path.insert(0, str(ROOT))
import opus  # noqa: F401,E402

import json  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from opus.checks import load_entry  # noqa: E402
from opus.config import DEV_START, SIZES, WINDOWS  # noqa: E402
from opus.data import load_full  # noqa: E402
from opus.engine import align_weights, backtest  # noqa: E402
from opus.sizing import scale_for_dd  # noqa: E402

KEYS = ("cagr", "max_dd", "calmar", "total_return", "final_nav", "g1_pass", "blown", "sharpe", "n_trades",
        "trades_per_week", "fees_paid", "funding_paid", "pct_months_up", "worst_month", "best_month")


def main():
    entry, tag, prev, out = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3], Path(sys.argv[4])
    out.mkdir(parents=True, exist_ok=True)
    sys.path.append(str(entry.parent))
    mod = load_entry(entry)
    bars = load_full()
    t0 = time.time()
    w = align_weights(mod.make_weights(bars), bars)
    info = {"tag": tag, "entry": str(entry), "name": mod.NAME, "rebalance": getattr(mod, "REBALANCE", None),
            "seconds_weights": round(time.time() - t0, 1)}
    w.to_parquet(out / f"{tag}.weights.parquet")
    reb = info["rebalance"]
    if prev != "-" and Path(prev).exists():
        pw = pd.read_parquet(prev)
        common = pw.index.intersection(w.index)
        a = w.loc[common].to_numpy()
        b = pw.loc[common].reindex(columns=w.columns).to_numpy()
        bad = ~np.isclose(a, b, rtol=1e-9, atol=1e-9, equal_nan=True)
        info["same_as_before"] = bool(not bad.any())
        info["bars_compared"] = int(len(common))
        if bad.any():
            r, c = np.argwhere(bad)[0]
            info["first_diff"] = {"time": str(common[r]), "coin": str(w.columns[c]), "now": float(a[r, c]),
                                  "before": float(b[r, c]), "n_diff": int(bad.sum())}
    t1 = time.time()
    cells = {}
    for wn, start in WINDOWS.items():
        for tgt in SIZES:
            s = scale_for_dd(w, bars, target=tgt, start=DEV_START, end=start, rebalance=reb)
            m = backtest(w, bars, start=start, scale=s, rebalance=reb).metrics()
            cells[f"{wn}|{int(round(tgt * 100))}"] = {"scale": s, **{k: m.get(k) for k in KEYS}}
    info["seconds_cells"] = round(time.time() - t1, 1)
    info["cells"] = cells
    (out / f"{tag}.json").write_text(json.dumps(info, indent=1, default=str))
    print(json.dumps({k: v for k, v in info.items() if k != "cells"}))


if __name__ == "__main__":
    main()
