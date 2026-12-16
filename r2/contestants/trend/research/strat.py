import numpy as np, pandas as pd
def trend_weights(bars, tf="1D", looks=(20,40,80,160), kind="sma", short=1.0, voltgt=True,
                  vol_n=30, step=None, fund_cut=None, longonly_btcfilter=False):
    d = bars.resample(tf)
    c = d.close
    sigs = []
    for L in looks:
        if kind == "sma":
            s = np.sign(c / c.rolling(L, min_periods=L).mean() - 1)
        elif kind == "mom":
            s = np.sign(c / c.shift(L) - 1)
        elif kind == "dc":
            hi = c.rolling(L, min_periods=L).max(); lo = c.rolling(L, min_periods=L).min()
            raw = pd.DataFrame(np.where(c >= hi, 1.0, np.where(c <= lo, -1.0, np.nan)), index=c.index, columns=c.columns)
            s = raw.ffill()
            s = s.where(c.rolling(L, min_periods=L).count() >= L)
        elif kind == "ema":
            f = c.ewm(span=L, min_periods=L).mean(); sl = c.ewm(span=4*L, min_periods=4*L).mean()
            s = np.sign(f / sl - 1)
        sigs.append(s)
    sig = sum(x.fillna(0.0) for x in sigs) / len(sigs)
    sig = sig.where(sig > 0, sig * short)
    if voltgt:
        r = np.log(c).diff()
        vol = r.rolling(vol_n, min_periods=vol_n).std()
        inv = (vol.mean(axis=1).values[:, None] / vol)  # relative inverse vol
        inv = 1.0 / vol
        w = sig * inv
        w = w.div(inv.notna().sum(axis=1), axis=0)
    else:
        w = sig.div(c.notna().sum(axis=1), axis=0)
    if fund_cut is not None:
        f = d.funding_rate
        w = w.where(~((w > 0) & (f > fund_cut)), w * 0.5)
    w = w.replace([np.inf, -np.inf], np.nan).fillna(0.0)
    if step:
        w = (w / step).round() * step
    return d.to_5m(w).fillna(0.0)
