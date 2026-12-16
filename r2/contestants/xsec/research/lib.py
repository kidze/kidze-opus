import numpy as np, pandas as pd
D = pd.read_pickle("htf_1h.pkl")
C = D["close"]; V = D["volume"]; F = D["fund"].fillna(0)
R = C.pct_change(fill_method=None).shift(-1)  # return over next hour after decision at close of row t
COINS = list(C.columns)

def sim(W, fee=0.001, start="2020-01-01", lag=0):
    """W: hourly target weights decided at row close (ffilled). Returns hourly pnl series."""
    W = W.reindex(C.index).ffill().fillna(0.0)
    W = W.where(C.notna(), 0.0)
    if lag: W = W.shift(lag).fillna(0.0)
    pnl = (W * R.fillna(0)).sum(1) - fee * W.diff().abs().sum(1).fillna(0) - (W * F / 8).sum(1)
    return pnl[start:]

def stats(p, label=""):
    nav = (1 + p).cumprod()
    yrs = (p.index[-1] - p.index[0]).days / 365.25
    cagr = nav.iloc[-1] ** (1 / yrs) - 1
    dd = (nav / nav.cummax() - 1).min()
    d = p.resample("1D").sum()
    sh = d.mean() / d.std() * np.sqrt(365)
    yr = p.groupby(p.index.year).sum()
    rec = p["2024":]; nr = (1 + rec).cumprod(); 
    rcal = ((nr.iloc[-1]) ** (365.25 / (rec.index[-1] - rec.index[0]).days) - 1) / -(nr / nr.cummax() - 1).min()
    return dict(lab=label, sh=round(sh, 2), cagr=round(cagr, 3), dd=round(dd, 3), cal=round(cagr / -dd, 2),
                rcal=round(rcal, 2), **{str(k): round(v, 2) for k, v in yr.items()})

def at_hours(W, every="24h", offset=0):
    """keep only rows at schedule (hour index i where (hour - offset) % n == 0), ffill"""
    n = int(pd.Timedelta(every) / pd.Timedelta("1h"))
    h = ((C.index.asi8 // 3_600_000_000) if C.index.asi8[0] < 1e17 else (C.index.asi8 // 3_600_000_000_000))
    # close of row = open + 1h
    m = ((h + 1 - offset) % n) == 0
    return W.where(pd.Series(m, index=C.index), np.nan).ffill()

def rank_ls(S, k=2):
    """long top k, short bottom k; equal weight, gross 1"""
    r = S.rank(axis=1, method="first")
    n = S.notna().sum(1)
    long = r.gt(n - k, axis=0) & S.notna()
    short = r.le(k, axis=0) & S.notna()
    W = long.astype(float) - short.astype(float)
    W = W.div((long.sum(1) + short.sum(1)).replace(0, np.nan), axis=0)
    W[n < 2 * k] = 0.0
    return W.fillna(0.0)

def zs_ls(S):
    """demeaned signal weights, gross 1"""
    Z = S.sub(S.mean(1), axis=0)
    return Z.div(Z.abs().sum(1).replace(0, np.nan), axis=0).fillna(0.0)
