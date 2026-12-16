import numpy as np, pandas as pd
BPD = {"4h": 6, "6h": 4, "8h": 3, "12h": 2}
def one(bars, tf, looks_days, short, vol_days, btc_gate, er_days, er_floor):
    m = BPD[tf]
    d = bars.resample(tf)
    c = d.close
    sig = 0.0
    for L in looks_days:
        n = L * m
        sig = sig + np.sign(c / c.rolling(n, min_periods=n).mean() - 1).fillna(0.0)
    sig = sig / len(looks_days)
    if btc_gate is not None:
        bsig = sig["btc"]
        alts = [x for x in c.columns if x != "btc"]
        up = (bsig > 0).astype(float)
        f = btc_gate + (1 - btc_gate) * up
        sig[alts] = sig[alts].where(sig[alts] <= 0, sig[alts].mul(f, axis=0))
    if er_days:
        n = er_days * m
        er = (c - c.shift(n)).abs() / c.diff().abs().rolling(n, min_periods=n).sum()
        fac = (er / er_floor).clip(upper=1.0).fillna(0.0)
        sig = sig * fac
    sig = sig.where(sig > 0, sig * short)
    vol = np.log(c).diff().rolling(vol_days * m, min_periods=vol_days * m).std() * np.sqrt(m)  # daily vol
    w = sig * (0.02 / vol)
    w = w.replace([np.inf, -np.inf], np.nan).fillna(0.0) / 6.0
    return d.to_5m(w).fillna(0.0)
def ens(bars, tfs=("4h","6h","8h","12h"), looks_days=(10,20,40), short=0.5, vol_days=30, btc_gate=None, er_days=0, er_floor=0.3):
    ws = [one(bars, tf, looks_days, short, vol_days, btc_gate, er_days, er_floor) for tf in tfs]
    return sum(ws) / len(ws)
