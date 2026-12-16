import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *; from strat3 import ens
import numpy as np, pandas as pd
b = bars()
d = b.resample("4h")
def overlay(w5, short_days, long_days, lo, hi):
    w4 = w5.reindex(d.close.index + pd.Timedelta("4h") - pd.Timedelta("5min")).set_axis(d.close.index)  # weight held at end of each 4h bar
    ret = d.close.pct_change()
    pr = (w4.shift(1) * ret).sum(axis=1)
    vs = pr.rolling(short_days*6, min_periods=short_days*6).std()
    vl = pr.rolling(long_days*6, min_periods=short_days*6).std()
    f = (vl / vs).clip(lo, hi).fillna(1.0)
    f = (f * 4).round() / 4
    return w5.mul(d.to_5m(f).fillna(1.0), axis=0)
for vd in [20, 30]:
    w = ens(b, vol_days=vd)
    for sd, ld, lo, hi in [(10, 180, 0.5, 1.5), (20, 365, 0.5, 1.5), (10, 365, 0.5, 1.0)]:
        print(vd, sd, ld, lo, hi, fmt(ev(overlay(w, sd, ld, lo, hi), reb="1D", full=True)), flush=True)
