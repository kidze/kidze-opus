import numpy as np, pandas as pd
D = pd.read_pickle(r"C:\kidze-opus\r2\contestants\macro\research\daily.pkl")
C = D["close"]; X = D["ext"]; FR = D["fr_mean"]
R = C.pct_change(fill_method=None).shift(-1)  # return of the day after decision row
FRn = (FR.shift(-1) * 3).fillna(0)
COINS = list(C.columns)
START = pd.Timestamp("2020-01-01", tz="UTC")

def sim(w, scale=1.0, fee=0.001, lag=0):
    w = w.reindex(C.index).fillna(0.0) * scale
    if lag: w = w.shift(lag).fillna(0.0)
    w = w[w.index >= START - pd.Timedelta("1D")]
    r = R.reindex(w.index).fillna(0.0); f = FRn.reindex(w.index)
    pnl = (w * r).sum(1) - (w * f).sum(1) - fee * w.diff().abs().fillna(w.abs()).sum(1)
    nav = (1 + pnl).cumprod()
    return nav

def mdd(nav): return float((nav / nav.cummax() - 1).min())
def calmar(nav, start=None):
    if start is not None: nav = nav[nav.index >= pd.Timestamp(start, tz="UTC")]; nav = nav / nav.iloc[0]
    yrs = (nav.index[-1] - nav.index[0]).days / 365.25
    cagr = nav.iloc[-1] ** (1 / yrs) - 1
    dd = mdd(nav)
    return cagr, dd, cagr / -dd if dd < 0 else np.nan

def size(w, target=0.2, fee=0.001):
    lo, hi = 0.0, 20.0
    g = w.abs().sum(1).max()
    hi = min(hi, 5.0 / g) if g > 0 else hi
    if mdd(sim(w, hi, fee)) > -target: return hi
    for _ in range(40):
        m = (lo + hi) / 2
        if mdd(sim(w, m, fee)) > -target: lo = m
        else: hi = m
    return (lo + hi) / 2

def report(w, name="", verbose=True):
    s = size(w)
    nav = sim(w, s)
    c, d, cal = calmar(nav)
    rc = calmar(nav, "2024-01-01")[2]; r25 = calmar(nav, "2025-01-01")
    c2 = calmar(sim(w, s, 0.002))[2]; cl = calmar(sim(w, s, lag=1))[2]
    yr = nav.resample("YE").last().pct_change(); yr.iloc[0] = nav.resample("YE").last().iloc[0] - 1
    turn = w.reindex(C.index).fillna(0).diff().abs().sum(1)
    tpw = (turn > 1e-9).sum() / ((C.index[-1] - START).days / 7)
    out = dict(name=name, s=round(s, 2), cagr=round(c, 3), cal=round(cal, 2), rec=round(rc, 2), r25=round(r25[0], 3),
               c2x=round(c2, 2), lag1d=round(cl, 2), tpw=round(tpw, 1),
               yrs=" ".join(f"{v:+.0%}" for v in yr.values))
    if verbose: print(out)
    return out
