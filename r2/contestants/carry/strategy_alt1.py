import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,F401
"""xs-mom-carry (market-neutral momentum + carry cross-section, 4h) plus a small time-series trend overlay:
each coin also gets sign(close / 50-day mean - 1) scaled to 50%/yr volatility, / 6 coins, at weight A_TREND.
The overlay adds a directional leg (long or short) that the neutral book lacks."""
import numpy as np
import pandas as pd
from strategy_primary import book, finish, PER_DAY

NAME = "xs-mom-carry-trend"
DESCRIPTION = ("xs-mom-carry market-neutral 4h book plus a 0.25-weight per-coin 50-day trend overlay "
               "(vol-scaled to 50%/yr per coin).")
REBALANCE = None
A_TREND = 0.25
TREND_L = 50     # days


def make_weights(bars, a_trend=A_TREND, trend_l=TREND_L, **kw):
    d, xs = book(bars, **kw)
    close = d.close
    vol = close.pct_change(fill_method=None).rolling(30 * PER_DAY).std() * np.sqrt(365 * PER_DAY)
    tr = np.sign(close / close.rolling(trend_l * PER_DAY).mean() - 1.0)
    trv = (tr * (0.5 / vol)).clip(-1, 1) / 6
    return finish(d, xs.fillna(0.0) + a_trend * trv.fillna(0.0))
