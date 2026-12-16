import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,F401
import numpy as np
import pandas as pd
from strategy_primary import scores, ROUND

NAME = "xs-mom-carry-vt"
DESCRIPTION = "xs-mom-carry with its book scaled to a constant volatility of its own past daily returns."
REBALANCE = None


def make_weights(bars, vol_l=60, target=0.4, cap=3.0, step=0.25, **kw):
    d, s = scores(bars, **kw)
    w = s.div(s.abs().sum(axis=1), axis=0).where(d.close.notna()).fillna(0.0)
    ret = d.close.pct_change(fill_method=None).fillna(0.0)
    r = (w.shift(1) * ret).sum(axis=1)            # book return of day t, known at the close of t
    pv = r.rolling(vol_l, min_periods=20).std() * np.sqrt(365)
    sc = (target / pv).clip(upper=cap).fillna(1.0)
    sc = (sc / step).round() * step                # coarse steps: fewer re-sizes
    w = w.mul(sc, axis=0)
    w = (w / ROUND).round() * ROUND
    return d.to_5m(w).fillna(0.0)
