import numpy as np, pandas as pd
from numba import njit

@njit(cache=True)
def _hyst(x, band):
    """x: 2D (T, K) normalized residual. state flips to +1 when x>band, -1 when x<-band, else keeps. NaN->0."""
    T, K = x.shape
    out = np.zeros((T, K))
    st = np.zeros(K)
    for t in range(T):
        for k in range(K):
            v = x[t, k]
            if v != v:
                st[k] = 0.0
            else:
                if v > band: st[k] = 1.0
                elif v < -band: st[k] = -1.0
                elif st[k] == 0.0:
                    st[k] = 1.0 if v > 0 else -1.0
            out[t, k] = st[k]
    return out

def ratio_weights(bars, lbs=(168,240,336,480,720), beta_win=720, reb_h=24, hyst=0.0, gross=1.0,
                  vol_win=720, hedge=True, phase=0, invvol=False, hfrac=1.0, brake=None):
    d = bars.resample("1h")
    lr = np.log(d.close)
    r1 = lr.diff()
    btc = r1["btc"]
    mp = beta_win // 2
    beta = r1.rolling(beta_win, min_periods=mp).cov(btc).div(btc.rolling(beta_win, min_periods=mp).var(), axis=0)
    vol = r1.rolling(vol_win, min_periods=vol_win // 2).std()
    alts = [c for c in bars.coins if c != "btc"]
    sg = None
    for lb in lbs:
        ret = lr.diff(lb)
        res = ret[alts].sub(beta[alts].mul(ret["btc"], axis=0))
        if hyst > 0:
            nz = res / (vol[alts] * np.sqrt(lb))
            s = pd.DataFrame(_hyst(nz.to_numpy(dtype=float), hyst), index=res.index, columns=alts)
            s = s.where(res.notna())
        else:
            s = np.sign(res)
        sg = s if sg is None else sg + s
    sg = sg / len(lbs)
    n = sg.notna().sum(axis=1)
    if invvol:
        iv = 1.0 / vol[alts]; iv = iv.div(iv.mean(axis=1), axis=0); sg = sg * iv
    tgt = sg.div(n.where(n >= 2), axis=0).fillna(0.0) * gross
    tgt["btc"] = hfrac * -(tgt[alts] * beta[alts]).sum(axis=1).fillna(0.0) if hedge else 0.0
    tgt = tgt[bars.coins]
    hrs = ((d.index - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta("1h")).to_numpy()
    mask = ((hrs - phase) % reb_h) == (reb_h - 1)
    held = tgt[mask].reindex(tgt.index).ffill()
    if brake is not None:
        bwin, bk, bfloor = brake
        pr = d.close.pct_change()
        rb = (held.shift(1) * pr).sum(axis=1)
        sd = rb.rolling(bwin, min_periods=bwin // 2).std()
        sc = (bk / sd).clip(upper=1.0).clip(lower=bfloor)
        m2 = (hrs % 24) == 23
        sc = sc[m2].reindex(sc.index).ffill().fillna(1.0)
        held = held.mul(sc, axis=0)
    return d.to_5m(held).fillna(0.0)


def xs_weights(bars, lbs=(168, 336, 720), reb_h=48, thr=0.0, gross=1.0, resid=False, beta_win=720, clip=2.0, phase=0):
    """cross-sectional momentum: average of cross-sectional z-scores of lb-hour log returns; dollar neutral."""
    d = bars.resample("1h")
    lr = np.log(d.close)
    coins = bars.coins
    if resid:
        r1 = lr.diff(); btc = r1["btc"]; mp = beta_win // 2
        beta = r1.rolling(beta_win, min_periods=mp).cov(btc).div(btc.rolling(beta_win, min_periods=mp).var(), axis=0)
    zs = []
    for lb in lbs:
        ret = lr.diff(lb)
        if resid:
            ret = ret.sub(beta.mul(ret["btc"], axis=0)); ret["btc"] = np.nan
        z = ret.sub(ret.mean(axis=1), axis=0).div(ret.std(axis=1), axis=0).clip(-clip, clip)
        zs.append(z)
    z = sum(zs) / len(zs)
    n = z.notna().sum(axis=1)
    z = z.sub(z.mean(axis=1), axis=0)
    z = z.div(z.abs().sum(axis=1), axis=0) * gross
    z = z.fillna(0.0).mul((n >= (3 if resid else 4)).astype(float), axis=0)
    if resid:
        r1 = lr.diff(); btc = r1["btc"]
        alts = [c for c in coins if c != "btc"]
        z["btc"] = -(z[alts] * beta[alts]).sum(axis=1).fillna(0.0)
    hrs = ((d.index - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta("1h")).to_numpy()
    mask = ((hrs - phase) % reb_h) == (reb_h - 1)
    T = z[coins].to_numpy(); out = np.zeros_like(T); cur = np.zeros(T.shape[1])
    for i in range(len(T)):
        if mask[i] and np.abs(T[i] - cur).sum() > thr:
            cur = T[i].copy()
        out[i] = cur
    held = pd.DataFrame(out, index=z.index, columns=coins)
    return d.to_5m(held).fillna(0.0)
