"""Conservative intrabar risk (report only; scoring stays on 5-minute closes).

For every bar, the account is valued as if EVERY held coin touched its adverse extreme of that bar at
the same moment (low for longs, high for shorts), starting from the NAV right after the previous
close's fills. This bounds the worst equity a 5-minute-close simulation cannot see (wicks) and flags
accounts that a wick could have wiped out before any 5-minute check.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def intrabar_worst(r, bars) -> dict:
    k0 = r.counters["k0"]
    q = r.positions.to_numpy()                      # contracts held over each window bar
    idx = r.positions.index
    hi = bars.high.loc[idx, r.positions.columns].to_numpy()
    lo = bars.low.loc[idx, r.positions.columns].to_numpy()
    cl = r.close.to_numpy()
    prev = np.vstack([r.open_px.to_numpy()[None, :], cl[:-1]])
    adverse = np.where(q > 0, lo, np.where(q < 0, hi, prev))
    move = np.nansum(q * (adverse - prev), axis=1)
    nav = r.nav.to_numpy()
    open_fees = float(r.fills.loc[r.fills["bar"] == k0 - 1, "fee"].sum())
    post = nav[:-1].copy()                           # NAV right after the previous close's fills
    post[0] = nav[0] - open_fees
    worst = post + move
    peak = np.maximum.accumulate(nav[:-1])
    dd = worst / peak - 1.0
    i = int(np.argmin(dd))
    return {"max_dd_intrabar": float(dd[i]), "worst_bar": str(idx[i]),
            "wiped_intrabar": bool((worst <= 0).any()),
            "max_dd_close": float((nav / np.maximum.accumulate(nav) - 1).min())}


def intrabar_series(r, bars) -> pd.Series:
    """Worst intrabar NAV per bar (for charts)."""
    k0 = r.counters["k0"]
    q = r.positions.to_numpy()
    idx = r.positions.index
    hi = bars.high.loc[idx, r.positions.columns].to_numpy()
    lo = bars.low.loc[idx, r.positions.columns].to_numpy()
    cl = r.close.to_numpy()
    prev = np.vstack([r.open_px.to_numpy()[None, :], cl[:-1]])
    adverse = np.where(q > 0, lo, np.where(q < 0, hi, prev))
    nav = r.nav.to_numpy()
    post = nav[:-1].copy()
    post[0] = nav[0] - float(r.fills.loc[r.fills["bar"] == k0 - 1, "fee"].sum())
    return pd.Series(post + np.nansum(q * (adverse - prev), axis=1), index=idx)
