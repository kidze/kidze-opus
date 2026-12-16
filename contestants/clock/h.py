import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
from opus.engine import backtest
bars = load_dev()
H1 = bars.resample("1h")
LR = np.log(H1.close/H1.close.shift(1))
COINS = bars.coins
def hold_from_entries(sig, entry_hours, Ln):
    """sig: hourly DataFrame (value valid at close of hour h). entry at hours in entry_hours; hold Ln hours."""
    m = np.asarray(sig.index.hour.isin(entry_hours))
    e = sig.fillna(0.0).where(pd.DataFrame(np.repeat(m[:,None],sig.shape[1],1),index=sig.index,columns=sig.columns))
    # forward fill for Ln-1 more hours (value stays through hours h..h+Ln-1), then 0
    W = e.ffill(limit=Ln-1).fillna(0.0)
    return W
def to_w(W):
    return H1.to_5m(W).fillna(0.0)
def ev(W, start="2020-01-01", end="2023-01-01", fee=0.001, scale=1.0, show=True, label=""):
    w = to_w(W)
    r = backtest(w, bars, start=pd.Timestamp(start,tz="UTC"), end=pd.Timestamp(end,tz="UTC"), fee=fee, scale=scale)
    m = r.metrics()
    if show:
        py = {k:round(v*100,1) for k,v in m['per_year'].items()}
        print(f"{label:30s} CAGR {m['cagr']*100:6.1f}% DD {m['max_dd']*100:6.1f}% Calmar {m['calmar']:5.2f} tr/wk {m['trades_per_week']:5.1f} gross {m['avg_gross']:.2f} yrs {py}")
    return r, m
def dd_scale(W, start="2020-01-01", end="2023-01-01", fee=0.001):
    from opus.sizing import scale_for_dd
    return scale_for_dd(to_w(W), bars, fee=fee, start=pd.Timestamp(start,tz="UTC"), end=pd.Timestamp(end,tz="UTC"))
