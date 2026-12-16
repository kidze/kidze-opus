import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus
from harness import *
import numpy as np, pandas as pd
b = bars()
TFS = {"4h": 6, "6h": 4, "8h": 3, "12h": 2}
def one(tf, m, fs_cut=None, fl_cut=None, fng_hi=None, fng_lo=None, short=0.5, vol_days=20):
    d = b.resample(tf); c = d.close
    sig = 0.0
    for L in (10,20,40):
        n = L*m; sig = sig + np.sign(c / c.rolling(n, min_periods=n).mean() - 1.0).fillna(0.0)
    sig = sig/3
    up = (sig["btc"] > 0).astype(float); alts = [x for x in sig.columns if x != "btc"]
    a = sig[alts]; sig[alts] = a.where(a <= 0, a.mul(up, axis=0))
    sig = sig.where(sig > 0, sig * short)
    f = d.funding_rate
    if fs_cut is not None: sig = sig.where(~((sig < 0) & (f < fs_cut)), 0.0)
    if fl_cut is not None: sig = sig.where(~((sig > 0) & (f > fl_cut)), sig*0.5)
    if fng_hi is not None:
        g = d.ext["fng"]; sig = sig.where(~((sig > 0) & (g > fng_hi).values[:, None]), sig*0.5)
    if fng_lo is not None:
        g = d.ext["fng"]; sig = sig.where(~((sig < 0) & (g < fng_lo).values[:, None]), 0.0)
    n = vol_days*m; vol = np.log(c).diff().rolling(n, min_periods=n).std()*np.sqrt(m)
    return d.to_5m((sig*0.02/vol).replace([np.inf,-np.inf],np.nan).fillna(0.0)/6).reindex(b.index).fillna(0.0)
def ens(**kw): return sum(one(tf, m, **kw) for tf, m in TFS.items())/4
for kw in KWS:
    print(kw, fmt(ev(ens(**kw), reb="1D", full=True)), flush=True)
