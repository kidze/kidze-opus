import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
from opus.engine import backtest, align_weights
from opus.sizing import scale_for_dd
BARS = None
def bars():
    global BARS
    if BARS is None: BARS = load_dev()
    return BARS
def ev(w, reb=None, full=True, tol=3e-3):
    b = bars(); w = align_weights(w, b)
    s = scale_for_dd(w, b, rebalance=reb, tol=tol)
    r = backtest(w, b, scale=s, rebalance=reb); m = r.metrics()
    out = dict(s=round(s,3), cagr=m['cagr'], dd=m['max_dd'], cal=m['calmar'], tpw=m['trades_per_week'])
    for st in ("2022-01-01","2024-01-01","2025-01-01"):
        mm = backtest(w, b, scale=s, rebalance=reb, start=pd.Timestamp(st, tz="UTC")).metrics()
        out['c'+st[2:4]] = mm['calmar']
    out['yrs'] = " ".join(f"{v:+.0%}" for v in m['per_year'].values())
    if full:
        out['c2x'] = backtest(w, b, scale=s, rebalance=reb, fee=0.002).metrics()['calmar']
        out['clag'] = backtest(w.shift(1).fillna(0.0), b, scale=s, rebalance=reb).metrics()['calmar']
    return out
def fmt(o):
    return " ".join(f"{k}={v:.2f}" if isinstance(v,float) else f"{k}={v}" for k,v in o.items())
