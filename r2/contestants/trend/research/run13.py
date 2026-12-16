import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *
import numpy as np, pandas as pd
b = bars()
def xs(tf, m, look_days, hold_tf=None, k=2, volnorm=True):
    d = b.resample(tf); c = d.close
    sc = 0
    for L in look_days:
        n = L*m
        r = np.log(c / c.shift(n))
        if volnorm:
            r = r / (np.log(c).diff().rolling(30*m, min_periods=30*m).std() * np.sqrt(n))
        sc = sc + r.rank(axis=1, pct=False)
    sc = sc.where(c.notna())
    rk = sc.rank(axis=1)
    nv = rk.notna().sum(axis=1)
    w = pd.DataFrame(0.0, index=c.index, columns=c.columns)
    w = w.mask(rk.le(k, axis=0) & (nv >= 4).values[:, None], -1.0)
    w = w.mask(rk.gt((nv - k), axis=0) & (nv >= 4).values[:, None], 1.0)
    vol = np.log(c).diff().rolling(30*m, min_periods=30*m).std() * np.sqrt(m)
    w = (w * 0.02 / vol).fillna(0.0) / 4
    return d.to_5m(w).fillna(0.0)
for tf, m in [("1D",1),("12h",2)]:
    for looks in [(7,),(14,),(30,),(7,14,30),(30,60,90)]:
        w = xs(tf, m, looks)
        print("xs", tf, looks, fmt(ev(w, reb="1D", full=False)), flush=True)
