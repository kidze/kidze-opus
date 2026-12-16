import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from opus.data import load_dev
from opus.engine import backtest
bars = load_dev()
import os
PH = int(os.environ.get("PH","0"))
ORG = pd.Timestamp("1970-01-01",tz="UTC") + pd.Timedelta(hours=PH)
D = bars.resample("1D", origin=ORG)
H4 = None
C = D.close.copy()
HI, LO = D.high, D.low
COINS = list(bars.coins)
listed = C.notna()

def ev(w, start="2020-01-01", end="2023-01-01", fee=0.001, rebalance=None, scale=1.0, full=False):
    r = backtest(w, bars, start=pd.Timestamp(start,tz="UTC"), end=pd.Timestamp(end,tz="UTC"), fee=fee, rebalance=rebalance, scale=scale)
    m = r.metrics()
    return m

def row(m):
    py = " ".join(f"{k[2:]}:{v:+.0%}" for k, v in m["per_year"].items())
    return f"CAGR {m['cagr']:+.1%} DD {m['max_dd']:.1%} Cal {m['calmar']:.2f} Sh {m['sharpe']:.2f} tr/wk {m['trades_per_week']:.1f} | {py}"

def to_w(wd):
    """daily weights frame (index daily open time) -> 5m weights"""
    return D.to_5m(wd.fillna(0.0)).fillna(0.0)

def vol_est(span=30):
    r = np.log(C).diff()
    return r.ewm(span=span, min_periods=20).std() * np.sqrt(365)

def tsmom_w(lbs=(20,40,80,160), vspan=30, tv=0.15, mode="sign", longscale=1.0, shortscale=1.0, cap=3.0, regime=None):
    r = np.log(C)
    sig = 0
    for L in lbs:
        ret = r - r.shift(L)
        if mode == "sign":
            s = np.sign(ret)
        else:
            s = np.tanh(ret / (vol_est(vspan) * np.sqrt(L / 365)) / 1.0)
        sig = sig + s
    sig = sig / len(lbs)
    sig = sig.where(listed)
    sig = np.where(sig > 0, sig * longscale, sig * shortscale)
    sig = pd.DataFrame(sig, index=C.index, columns=COINS)
    v = vol_est(vspan)
    n = listed.sum(axis=1).clip(lower=1)
    w = sig * (tv / v).clip(upper=cap)
    w = w.div(n, axis=0)
    return w.where(listed)

from opus.engine import funding_for
_f = pd.DataFrame(funding_for(bars), index=bars.index, columns=COINS)
FD = _f.resample(pd.Timedelta("24h"), origin=ORG, label="left", closed="left").sum().reindex(C.index).fillna(0.0)   # funding per day per coin (evaluation only)
RET = C.pct_change().fillna(0.0)

def fast(wd, start="2020-01-01", end="2023-01-01", fee=0.001, scale=None, dd_target=None):
    """daily approx: weights wd known at day close (index=open time of day), applied to next day's return. returns dict"""
    w = wd.fillna(0.0)
    wl = w.shift(1).fillna(0.0)               # held during day t
    pnl = (wl * (RET - FD)).sum(axis=1) - fee * (w.diff().abs().fillna(0.0)).sum(axis=1).shift(1).fillna(0.0)
    p = pnl.loc[start:end]
    if dd_target is not None:
        nav = (1 + p).cumprod(); dd = (nav/nav.cummax()-1).min()
        s = dd_target/abs(dd)
        for _ in range(8):
            nav = (1+p*s).cumprod(); dd=(nav/nav.cummax()-1).min(); s *= dd_target/abs(dd)
        p = p*s
    nav = (1 + p).cumprod()
    yrs = len(p)/365.25
    cagr = nav.iloc[-1]**(1/yrs)-1
    dd = (nav/nav.cummax()-1).min()
    sh = p.mean()/p.std()*np.sqrt(365)
    py = {str(y): float((1+p[p.index.year==y]).prod()-1) for y in sorted(set(p.index.year))}
    turn = w.diff().abs().sum(axis=1).loc[start:end].sum()/yrs
    return dict(cagr=cagr, dd=dd, calmar=cagr/abs(dd), sharpe=sh, py=py, turn=turn)

def frow(f):
    return f"CAGR {f['cagr']:+.1%} DD {f['dd']:.1%} Cal {f['calmar']:.2f} Sh {f['sharpe']:.2f} turn {f['turn']:.0f}/y | " + " ".join(f"{k[2:]}:{v:+.0%}" for k,v in f['py'].items())

LOGC = np.log(C)
def sig_ret(L, kind="sign", z=1.0):
    ret = LOGC - LOGC.shift(L)
    if kind == "sign": return np.sign(ret)
    v = vol_est(30) / np.sqrt(365)
    return np.tanh(ret / (v * np.sqrt(L)) / z)

def sig_ema(f, s, norm=True):
    ef = C.ewm(span=f, min_periods=f).mean(); es = C.ewm(span=s, min_periods=s).mean()
    x = (ef - es) / C
    if not norm: return np.sign(x)
    v = vol_est(30) / np.sqrt(365)
    return np.tanh(x / (v * np.sqrt(s)) / 0.5)

def sig_donch(L):
    hi = HI.rolling(L).max().shift(1); lo = LO.rolling(L).min().shift(1)
    # position within channel -> [-1,1], uses lagged channel including today's close
    mid = (hi + lo) / 2
    return ((C - mid) / ((hi - lo) / 2)).clip(-1, 1)

def sig_tstat(L):
    r = np.log(C).diff()
    t = r.rolling(L).mean() / r.rolling(L).std() * np.sqrt(L)
    return np.tanh(t / 1.5)

def make_w(S, vspan=30, tv=0.15, cap=3.0, lscale=1.0, sscale=1.0):
    S = S.where(listed)
    S = S.where(S <= 0, S * lscale)
    S = S.where(S >= 0, S * sscale)
    v = vol_est(vspan)
    n = listed.sum(axis=1).clip(lower=1)
    w = S * (tv / v).clip(upper=cap)
    return w.div(n, axis=0).where(listed)

def blend(sigs):
    out = sigs[0]
    for s in sigs[1:]: out = out + s
    return out / len(sigs)

from numba import njit
@njit(cache=True)
def _chan(close, high, low, atr, N, k, shortok):
    n = len(close); pos = np.zeros(n); st = 0; ext = 0.0
    for i in range(N, n):
        if close[i] != close[i] or atr[i] != atr[i]:
            pos[i] = 0; st = 0; continue
        hh = -1e300; ll = 1e300
        for j in range(i - N, i):
            if high[j] > hh: hh = high[j]
            if low[j] < ll: ll = low[j]
        if st == 0:
            if close[i] > hh: st = 1; ext = close[i]
            elif shortok and close[i] < ll: st = -1; ext = close[i]
        elif st == 1:
            if close[i] > ext: ext = close[i]
            if close[i] < ext - k * atr[i]:
                st = 0
                if shortok and close[i] < ll: st = -1; ext = close[i]
        else:
            if close[i] < ext: ext = close[i]
            if close[i] > ext + k * atr[i]:
                st = 0
                if close[i] > hh: st = 1; ext = close[i]
        pos[i] = st
    return pos

def sig_chan(N, k, shortok=True, atrn=20):
    tr = pd.concat([ (HI-LO), (HI-C.shift(1)).abs(), (LO-C.shift(1)).abs()],axis=0).groupby(level=0).max() if False else None
    out = pd.DataFrame(0.0, index=C.index, columns=COINS)
    for c in COINS:
        pc = C[c].shift(1)
        tr = np.maximum(HI[c]-LO[c], np.maximum((HI[c]-pc).abs(), (LO[c]-pc).abs()))
        atr = tr.rolling(atrn).mean()
        out[c] = _chan(C[c].to_numpy(float), HI[c].to_numpy(float), LO[c].to_numpy(float), atr.to_numpy(float), N, k, shortok)
    return out
