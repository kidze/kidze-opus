import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa
import numpy as np, pandas as pd
sys.path.insert(0, r"C:\kidze-opus\r2\contestants\swing")
import strategy_primary as sp
NAME="q"; DESCRIPTION="x"; REBALANCE=None
MODE = sys.argv[2]
def deadband(x, band):
    v = x.to_numpy(); out = np.zeros_like(v); cur = 0.0
    for i, a in enumerate(v):
        if abs(a - cur) >= band - 1e-12: cur = a
        out[i] = cur
    return pd.Series(out, index=x.index)
def make_weights(bars):
    h = bars.resample("1h")
    s = sp.signal(h); vs = sp.vol_scale(h, bars.coins)
    if MODE == "q25": s = (s*4).round()/4
    elif MODE == "q50": s = (s*2).round()/2
    elif MODE == "db2": s = deadband(s, 2/16)
    elif MODE == "db3": s = deadband(s, 3/16)
    elif MODE == "vs5": vs = ((vs*2).round()/2).clip(lower=0.5)
    e = s*vs
    w = pd.DataFrame({c: e for c in bars.coins}, index=e.index) / len(bars.coins)
    return h.to_5m(w.where(h.close.notna(), 0.0)).fillna(0.0)
