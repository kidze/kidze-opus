import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *
import numpy as np, pandas as pd
import importlib.util
spec = importlib.util.spec_from_file_location("sp", "strategy_primary.py"); sp = importlib.util.module_from_spec(spec); spec.loader.exec_module(sp)
b = bars()
def xs(tf, m, look_days, k=2):
    d = b.resample(tf); c = d.close
    sc = 0
    for L in look_days:
        n = L*m
        r = np.log(c / c.shift(n)) / (np.log(c).diff().rolling(30*m, min_periods=30*m).std() * np.sqrt(n))
        sc = sc + r.rank(axis=1)
    sc = sc.where(c.notna())
    rk = sc.rank(axis=1); nv = rk.notna().sum(axis=1)
    ok = (nv >= 4).values[:, None]
    w = pd.DataFrame(0.0, index=c.index, columns=c.columns)
    w = w.mask(rk.le(k, axis=0) & ok, -1.0).mask(rk.gt(nv - k, axis=0) & ok, 1.0)
    vol = np.log(c).diff().rolling(30*m, min_periods=30*m).std() * np.sqrt(m)
    w = (w * 0.02 / vol).fillna(0.0) / 4
    return d.to_5m(w).reindex(b.index).fillna(0.0)
clocks = {"4h":6,"6h":4,"8h":3,"12h":2,"1D":1}
for looks in [(7,14,30),(14,),(10,20)]:
    wx = sum(xs(tf, m, looks) for tf, m in clocks.items())/len(clocks)
    print("xsens", looks, fmt(ev(wx, reb="1D", full=True)), flush=True)
    if looks == (7,14,30):
        WX = wx
wp = sp.make_weights(b)
r1 = backtest(wp, b, rebalance="1D").nav.resample("1D").last().pct_change()
r2 = backtest(WX, b, rebalance="1D").nav.resample("1D").last().pct_change()
print("corr daily", r1.corr(r2))
for a in [0.25, 0.4]:
    sx = wp.abs().sum(axis=1).mean() / WX.abs().sum(axis=1).mean()
    w = (1-a)*wp + a*WX*sx
    print("blend", a, fmt(ev(w, reb="1D", full=True)), flush=True)
