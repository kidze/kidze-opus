import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,F401
import numpy as np
import pandas as pd
from strategy_primary import scores, ROUND

NAME = "xs-mom-carry-stop"
DESCRIPTION = "xs-mom-carry; a coin is flattened for the rest of the UTC day once it moves k daily-sigmas against it."
REBALANCE = None


def make_weights(bars, k=3.0, vol_l=30, **kw):
    d, s = scores(bars, **kw)
    w = s.div(s.abs().sum(axis=1), axis=0)
    w = ((w / ROUND).round() * ROUND).where(d.close.notna()).fillna(0.0)
    sig = d.close.pct_change(fill_method=None).rolling(vol_l, min_periods=10).std()
    w5 = d.to_5m(w).fillna(0.0)
    anchor = d.to_5m(d.close)                       # the close the weight was set at
    thr = d.to_5m(sig) * k
    move = bars.close / anchor - 1.0
    adverse = (-np.sign(w5) * move) > thr
    # once hit, stay flat until the next daily decision (the anchor changes)
    grp = anchor.notna().cumsum()  # placeholder (not used)
    day = w5.index.floor("1D")
    hit = adverse.astype(float).groupby(day).cummax().astype(bool)
    # the weight set at day D's close applies from D+1 00:00 to D+1 23:55 -> same UTC-day grouping
    return w5.where(~hit, 0.0)
