import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus
import numpy as np, pandas as pd
from numba import njit
from opus.data import load_dev

COINS = ["btc","eth","sol","xrp","ada","doge"]
_B = None
def bars():
    global _B
    if _B is None: _B = load_dev()
    return _B

def htf(rule):
    b = bars(); d = b.resample(rule); return d

def stats(ret, per_year_hours=24*365.25, label=""):
    """ret: Series of per-period portfolio returns on equal-spaced grid"""
    r = ret.fillna(0.0)
    nav = (1+r).cumprod()
    n = len(r)
    yrs = n/per_year_hours
    cagr = nav.iloc[-1]**(1/yrs)-1 if nav.iloc[-1]>0 else -1
    dd = (nav/nav.cummax()-1).min()
    return dict(cagr=cagr, mdd=dd, calmar=cagr/abs(dd) if dd<0 else np.nan, sharpe=r.mean()/r.std()*np.sqrt(per_year_hours) if r.std()>0 else 0)

def by_year(ret):
    r = ret.fillna(0.0)
    return {y: float((1+g).prod()-1) for y,g in r.groupby(r.index.year)}

from opus.engine import backtest
from opus.sizing import scale_for_dd
UTC = "UTC"
def T(s): return pd.Timestamp(s, tz="UTC")

@njit(cache=True)
def chan_dir(high, low, close, atr, N, M, k, shorts, ok, longs):
    n = len(close)
    d = np.zeros(n)
    pos = 0
    ext = 0.0
    for i in range(n):
        if i < max(N, M) + 1 or np.isnan(close[i]) or np.isnan(atr[i]) or np.isnan(close[i-N]):
            d[i] = 0; pos = 0; continue
        hh = -1e300; ll = 1e300
        for j in range(i-N, i):
            if high[j] > hh: hh = high[j]
            if low[j] < ll: ll = low[j]
        xh = -1e300; xl = 1e300
        for j in range(i-M, i):
            if high[j] > xh: xh = high[j]
            if low[j] < xl: xl = low[j]
        if pos == 1:
            if close[i] > ext: ext = close[i]
            if close[i] < xl or (k > 0 and close[i] < ext - k*atr[i]):
                pos = 0
        elif pos == -1:
            if close[i] < ext: ext = close[i]
            if close[i] > xh or (k > 0 and close[i] > ext + k*atr[i]):
                pos = 0
        if pos == 0:
            if close[i] > hh and ok[i] and longs:
                pos = 1; ext = close[i]
            elif close[i] < ll and ok[i] and shorts:
                pos = -1; ext = close[i]
        d[i] = pos
    return d

def atr_df(d, n):
    pc = d.close.shift(1)
    tr = pd.concat({c: pd.concat([d.high[c]-d.low[c], (d.high[c]-pc[c]).abs(), (d.low[c]-pc[c]).abs()],axis=1).max(axis=1) for c in d.close.columns},axis=1)
    return tr.ewm(alpha=1/n, adjust=False, min_periods=n).mean()

def ev(w, start="2020-01-01", end="2023-01-01", fee=0.001, scale=None, official=True, rebalance=None):
    b = bars()
    s, e = T(start), T(end)
    if scale is None:
        scale = scale_for_dd(w, b, start=s, end=e, fee=fee, rebalance=rebalance) if official else 1.0
    r = backtest(w, b, start=s, end=e, fee=fee, scale=scale, rebalance=rebalance)
    m = r.metrics()
    nav = r.nav
    ye = nav.groupby(nav.index.year).last()
    pre = ye.shift(1); pre.iloc[0] = nav.iloc[0]
    py = (ye/pre-1).round(3).to_dict()
    out = dict(cagr=m['cagr'], mdd=m['max_dd'], calmar=m['calmar'], tpw=m['trades_per_week'], scale=scale, py=py)
    return out, r

def show(tag, o):
    py = " ".join(f"{y%100}:{v:+.2f}" for y,v in o['py'].items())
    print(f"{tag:34s} cagr {o['cagr']:+.2f} mdd {o['mdd']:+.2f} cal {o['calmar']:+.2f} tpw {o['tpw']:.1f} sc {o['scale']:.2f} | {py}", flush=True)

@njit(cache=True)
def chan_dir2(high, low, close, atr, N, M, k, okL, okS, flip):
    """like chan_dir but separate entry permissions for long/short. flip=True: reverse directly on opposite signal"""
    n = len(close)
    d = np.zeros(n)
    pos = 0
    ext = 0.0
    for i in range(n):
        if i < max(N, M) + 1 or np.isnan(close[i]) or np.isnan(atr[i]) or np.isnan(close[i-N]):
            d[i] = 0; pos = 0; continue
        hh = -1e300; ll = 1e300
        for j in range(i-N, i):
            if high[j] > hh: hh = high[j]
            if low[j] < ll: ll = low[j]
        xh = -1e300; xl = 1e300
        for j in range(i-M, i):
            if high[j] > xh: xh = high[j]
            if low[j] < xl: xl = low[j]
        if pos == 1:
            if close[i] > ext: ext = close[i]
            if close[i] < xl or (k > 0 and close[i] < ext - k*atr[i]):
                pos = 0
        elif pos == -1:
            if close[i] < ext: ext = close[i]
            if close[i] > xh or (k > 0 and close[i] > ext + k*atr[i]):
                pos = 0
        if pos == 0:
            if close[i] > hh and okL[i]:
                pos = 1; ext = close[i]
            elif close[i] < ll and okS[i]:
                pos = -1; ext = close[i]
        d[i] = pos
    return d
