import numpy as np, pandas as pd
BPD = {"1h": 24, "2h": 12, "4h": 6, "6h": 4, "8h": 3, "12h": 2}
def one(bars, tf, looks_days, short, vol_days, gate_long=0.0, gate_short=1.0):
    m = BPD[tf]
    d = bars.resample(tf)
    c = d.close
    sig = 0.0
    for L in looks_days:
        n = L * m
        sig = sig + np.sign(c / c.rolling(n, min_periods=n).mean() - 1).fillna(0.0)
    sig = sig / len(looks_days)
    bsig = sig["btc"].copy()
    alts = [x for x in c.columns if x != "btc"]
    fl = gate_long + (1 - gate_long) * (bsig > 0).astype(float)    # alt longs scaled when BTC trend not up
    fs = gate_short + (1 - gate_short) * (bsig < 0).astype(float)  # alt shorts scaled when BTC trend not down
    a = sig[alts]
    sig[alts] = a.where(a <= 0, a.mul(fl, axis=0)).where(a >= 0, a.mul(fs, axis=0))
    sig = sig.where(sig > 0, sig * short)
    vol = np.log(c).diff().rolling(vol_days * m, min_periods=vol_days * m).std() * np.sqrt(m)
    w = sig * (0.02 / vol)
    w = w.replace([np.inf, -np.inf], np.nan).fillna(0.0) / 6.0
    return d.to_5m(w).fillna(0.0)
def ens(bars, tfs=("4h","6h","8h","12h"), looks_days=(10,20,40), short=0.5, vol_days=30, gate_long=0.0, gate_short=1.0):
    ws = [one(bars, tf, looks_days, short, vol_days, gate_long, gate_short) for tf in tfs]
    return sum(ws) / len(ws)
