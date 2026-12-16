import numpy as np, pandas as pd
import trendlib as T

def daily(bars, ph=0):
    origin = pd.Timestamp("1970-01-01", tz="UTC") + pd.Timedelta(hours=ph)
    D = bars.resample("24h", origin=origin)
    return D, D.close, D.high, D.low

def xs_mom(C, L=30, top=2, vspan=60):
    """dollar-neutral: long top-`top` coins by vol-adjusted L-day return, short bottom-`top`; inverse-vol sized."""
    r = np.log(C) - np.log(C).shift(L)
    v = T.vol_ann(C, vspan)
    z = r / (v * np.sqrt(L / 365))
    listed = C.notna()
    z = z.where(listed)
    rk = z.rank(axis=1, ascending=False)
    n = listed.sum(axis=1)
    w = pd.DataFrame(0.0, index=C.index, columns=C.columns)
    long_ = (rk <= top) & (n >= 2 * top).values[:, None]
    short_ = (rk > (n - top).values[:, None]) & (n >= 2 * top).values[:, None]
    iv = (0.3 / v).clip(upper=3)
    w = (long_.astype(float) - short_.astype(float)) * iv
    return w.div(2 * top, axis=0).where(listed)

def xs_rev(C, L=3, top=2, vspan=60):
    r = np.log(C) - np.log(C).shift(L)
    v = T.vol_ann(C, vspan)
    z = (r / (v * np.sqrt(L / 365))).where(C.notna())
    rk = z.rank(axis=1, ascending=False)
    n = C.notna().sum(axis=1)
    ok = (n >= 2 * top).values[:, None]
    short_ = (rk <= top) & ok          # fade winners
    long_ = (rk > (n - top).values[:, None]) & ok
    iv = (0.3 / v).clip(upper=3)
    w = (long_.astype(float) - short_.astype(float)) * iv
    return w.div(2 * top, axis=0).where(C.notna())

def rel_trend(C, HI, LO, vspan=60, tv=0.3):
    """trend on log(alt/btc) via breakout ensemble; long alt / short btc (or reverse)."""
    out = pd.DataFrame(0.0, index=C.index, columns=C.columns)
    v = T.vol_ann(C, vspan)
    for c in C.columns:
        if c == "btc": continue
        ratio = C[c] / C["btc"]
        hi = (HI[c] / C["btc"]); lo = (LO[c] / C["btc"])   # approx
        Cr = pd.DataFrame({c: ratio}); Hr = pd.DataFrame({c: hi}); Lr = pd.DataFrame({c: lo})
        s = T.blend([T.sig_chan(Cr, Hr, Lr, N, k) for N in (10, 20, 40, 80) for k in (2.0, 3.0)])[c]
        sz = (tv / v[c]).clip(upper=3)
        out[c] += s * sz / 5
        out["btc"] -= s * sz / 5
    return out
