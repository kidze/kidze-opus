import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *
import trend_core as tc
import numpy as np, pandas as pd
b = bars(); d = b.resample("4h")
w = tc.trend_weights(b, 0.5, 0.00005)
def overlay(w5, sd, ld, lo, hi):
    w4 = w5.reindex(d.close.index + pd.Timedelta("4h") - pd.Timedelta("5min")).set_axis(d.close.index)
    pr = (w4.shift(1) * d.close.pct_change()).sum(axis=1)
    vs = pr.rolling(sd*6, min_periods=sd*6).std(); vl = pr.rolling(ld*6, min_periods=sd*6).std()
    f = ((vl / vs).clip(lo, hi).fillna(1.0) * 4).round() / 4
    return w5.mul(d.to_5m(f).reindex(b.index).fillna(1.0), axis=0)
for sd, ld, lo, hi in [(10, 365, 0.5, 1.0), (10, 180, 0.5, 1.5)]:
    print("ovl", sd, ld, lo, hi, fmt(ev(overlay(w, sd, ld, lo, hi), reb="1D", full=True)), flush=True)
# longer-horizon sibling for diversification
tc.LOOKS_DAYS = (20, 40, 80)
w2 = tc.trend_weights(b, 0.5, 0.00005)
print("looks 20/40/80", fmt(ev(w2, reb="1D", full=True)), flush=True)
n1 = backtest(w, b, rebalance="1D").nav.resample("1D").last().pct_change()
n2 = backtest(w2, b, rebalance="1D").nav.resample("1D").last().pct_change()
print("corr", n1.corr(n2))
