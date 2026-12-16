import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,F401
"""xs-mom-carry with volatility targeting: the market-neutral momentum + carry 4h book is scaled by
40%/yr divided by the realized volatility of its own past daily book returns (mean of the 30/60/90-day
estimates), capped at 3x, in 0.25 steps. Calm regimes get more size, wild ones less."""
import numpy as np
import pandas as pd
from strategy_primary import book, finish

NAME = "xs-mom-carry-voltarget"
DESCRIPTION = ("xs-mom-carry 4h book scaled to 40%/yr volatility of its own past daily returns "
               "(mean of 30/60/90-day estimates, cap 3x, 0.25 steps).")
REBALANCE = None
VOL_L = (30, 60, 90)   # days
TARGET = 0.4
CAP = 3.0
STEP = 0.25


def make_weights(bars, vol_l=VOL_L, target=TARGET, cap=CAP, step=STEP, **kw):
    d, w = book(bars, **kw)
    w = w.fillna(0.0)
    ret = d.close.pct_change(fill_method=None).fillna(0.0)
    r = (w.shift(1) * ret).sum(axis=1)                       # book return of bar t, known at its close
    r_day = r.resample("1D").sum()                           # daily book return (day complete at its last 4h bar)
    pv = sum(r_day.rolling(L, min_periods=20).std() for L in vol_l) / len(vol_l) * np.sqrt(365)
    sc = (target / pv).clip(upper=cap).fillna(1.0)
    sc = (sc / step).round() * step
    # a day's scale is known only after that day's last bar: apply it from the next day on
    sc_next = sc.shift(1)
    sc4 = sc_next.reindex(w.index.floor("1D")).set_axis(w.index).fillna(1.0)
    return finish(d, w.mul(sc4, axis=0))
