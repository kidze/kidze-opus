"""Volatility-regime breakouts on 4h bars, six coins long/short: half Donchian-channel breakouts (lookbacks 40/80/160, exits at 0.5/0.75/1.0x channel), half Keltner-band breakouts (EMA 20-160, 1-2 ATR); entries only while short-term ATR is expanding vs medium-term ATR; averaged over four 4h grid phases; daily inverse-vol sizing with a portfolio vol cap."""
"""Core breakout engine: Donchian / Keltner breakout ensembles + range-expansion filter + daily vol sizing + portfolio vol cap."""
import numpy as np, pandas as pd
from numba import njit

@njit
def _chan(high, low, close, N, M, okL, okS):
    n = len(close)
    d = np.zeros(n)
    pos = 0
    for i in range(n):
        if i < max(N, M) + 1 or np.isnan(close[i]) or np.isnan(close[i-N]):
            d[i] = 0; pos = 0; continue
        hh = -1e300; ll = 1e300
        for j in range(i-N, i):
            if high[j] > hh: hh = high[j]
            if low[j] < ll: ll = low[j]
        xh = -1e300; xl = 1e300
        for j in range(i-M, i):
            if high[j] > xh: xh = high[j]
            if low[j] < xl: xl = low[j]
        if pos == 1 and close[i] < xl: pos = 0
        elif pos == -1 and close[i] > xh: pos = 0
        if pos == 0:
            if close[i] > hh and okL[i]: pos = 1
            elif close[i] < ll and okS[i]: pos = -1
        d[i] = pos
    return d

@njit
def _kel(close, ema, atr, k, kx, okL, okS):
    n = len(close); d = np.zeros(n); pos = 0
    for i in range(n):
        if np.isnan(close[i]) or np.isnan(atr[i]) or np.isnan(ema[i]):
            d[i] = 0; pos = 0; continue
        if pos == 1 and close[i] < ema[i] - kx*atr[i]: pos = 0
        elif pos == -1 and close[i] > ema[i] + kx*atr[i]: pos = 0
        if pos == 0:
            if close[i] > ema[i] + k*atr[i] and okL[i]: pos = 1
            elif close[i] < ema[i] - k*atr[i] and okS[i]: pos = -1
        d[i] = pos
    return d

def _atr(d, n):
    pc = d.close.shift(1)
    out = {}
    for c in d.close.columns:
        tr = pd.concat([d.high[c]-d.low[c], (d.high[c]-pc[c]).abs(), (d.low[c]-pc[c]).abs()], axis=1).max(axis=1)
        out[c] = tr.ewm(alpha=1.0/n, adjust=False, min_periods=n).mean()
    return pd.DataFrame(out)

def directions(bars, tf="4h", kind="donchian", spans=(40, 80, 160), mratio=(0.5, 0.75, 1.0), ks=(1.0, 2.0), kx=1.0,
               filters=((10, 60, 1.0),), shorts=True, offset_h=0):
    """Average direction in [-1, 1] over (lookback x exit-ratio/band x filter-variant) components on the HTF grid."""
    d = bars.resample(tf, origin=pd.Timestamp("1970-01-01", tz="UTC") + pd.Timedelta(hours=offset_h)) if offset_h else bars.resample(tf)
    A = _atr(d, 14)
    cache = {}
    def atr(n):
        if n not in cache: cache[n] = _atr(d, n)
        return cache[n]
    mrs = tuple(mratio) if isinstance(mratio, (tuple, list)) else (mratio,)
    D = pd.DataFrame(0.0, index=d.index, columns=d.close.columns)
    flt = filters if filters else ((None, None, None),)
    for c in d.close.columns:
        acc = np.zeros(len(d.index)); cnt = 0
        for (fa, sl, thr) in flt:
            ok = (atr(fa)[c]/atr(sl)[c] > thr).fillna(False).to_numpy() if thr is not None else np.ones(len(d.index), bool)
            oks = ok if shorts else np.zeros(len(ok), bool)
            for N in spans:
                if kind == "donchian":
                    for mr in mrs:
                        acc += _chan(d.high[c].to_numpy(), d.low[c].to_numpy(), d.close[c].to_numpy(), int(N), max(1, int(N*mr)), ok, oks)
                        cnt += 1
                else:
                    ema = d.close[c].ewm(span=int(N), adjust=False).mean().to_numpy()
                    for k in ks:
                        acc += _kel(d.close[c].to_numpy(), ema, A[c].to_numpy(), float(k), float(kx), ok, oks)
                        cnt += 1
        D[c] = acc/cnt
    return d, D

def sizing(bars, d, D, tgt=0.02, vwin=30, cap=3.0, pvol=0.04, covwin=60, quant=10):
    d1 = bars.resample("1D")
    r1 = np.log(d1.close).diff()
    size1 = (tgt/r1.rolling(vwin).std()).clip(upper=cap)
    size = d1.to_5m(size1).reindex(d.index, method="ffill")   # value of the last CLOSED daily bar at each HTF bar open
    W = D*size.fillna(0.0)
    if pvol is not None:
        days = d1.index
        r = r1.fillna(0.0).to_numpy()
        scal = np.ones(len(days))
        Wn = W.to_numpy(); barlen = d.bar_len
        for j in range(covwin, len(days)):
            t_close = days[j] + pd.Timedelta("1D")           # daily bar j closes at t_close
            k = int(d.index.searchsorted(t_close - barlen, side="right")) - 1   # last HTF bar closed by t_close
            if k < 0: continue
            C = np.cov(r[j-covwin+1:j+1].T)
            w = np.nan_to_num(Wn[k])
            v = float(w @ np.nan_to_num(C) @ w)**0.5
            if v > 0: scal[j] = min(1.0, pvol/v)
        s = pd.Series(scal, index=days)
        sc = d1.to_5m(s).reindex(d.index, method="ffill").fillna(1.0)   # visible after the daily bar closed
        sc = (sc*quant).round()/quant
        W = W.mul(sc, axis=0)
    return W

def make(bars, tf="4h", **kw):
    dk = {k: kw.pop(k) for k in list(kw) if k in ("kind", "spans", "mratio", "ks", "kx", "filters", "shorts", "offset_h")}
    d, D = directions(bars, tf, **dk)
    W = sizing(bars, d, D, **kw)
    return d.to_5m(W).fillna(0.0)


NAME = 'bo-expansion-blend'
DESCRIPTION = 'Volatility-regime breakouts on 4h bars, six coins long/short: half Donchian-channel breakouts (lookbacks 40/80/160, exits at 0.5/0.75/1.0x channel), half Keltner-band breakouts (EMA 20-160, 1-2 ATR); entries only while short-term ATR is expanding vs medium-term ATR; averaged over four 4h grid phases; daily inverse-vol sizing with a portfolio vol cap.'
REBALANCE = "1D"
PARTS = [{'tf': '4h', 'offset_h': 0, 'kind': 'donchian', 'spans': (40, 80, 160), 'mratio': (0.5, 0.75, 1.0), 'filters': ((5, 30, 1.1), (5, 60, 1.1), (10, 30, 1.0), (10, 60, 1.0))}, {'tf': '4h', 'offset_h': 1, 'kind': 'donchian', 'spans': (40, 80, 160), 'mratio': (0.5, 0.75, 1.0), 'filters': ((5, 30, 1.1), (5, 60, 1.1), (10, 30, 1.0), (10, 60, 1.0))}, {'tf': '4h', 'offset_h': 2, 'kind': 'donchian', 'spans': (40, 80, 160), 'mratio': (0.5, 0.75, 1.0), 'filters': ((5, 30, 1.1), (5, 60, 1.1), (10, 30, 1.0), (10, 60, 1.0))}, {'tf': '4h', 'offset_h': 3, 'kind': 'donchian', 'spans': (40, 80, 160), 'mratio': (0.5, 0.75, 1.0), 'filters': ((5, 30, 1.1), (5, 60, 1.1), (10, 30, 1.0), (10, 60, 1.0))}, {'tf': '4h', 'offset_h': 0, 'kind': 'keltner', 'spans': (20, 40, 80, 160), 'ks': (1.0, 2.0), 'kx': 1.0, 'filters': ((5, 30, 1.1), (5, 60, 1.1), (10, 30, 1.0), (10, 60, 1.0))}, {'tf': '4h', 'offset_h': 1, 'kind': 'keltner', 'spans': (20, 40, 80, 160), 'ks': (1.0, 2.0), 'kx': 1.0, 'filters': ((5, 30, 1.1), (5, 60, 1.1), (10, 30, 1.0), (10, 60, 1.0))}, {'tf': '4h', 'offset_h': 2, 'kind': 'keltner', 'spans': (20, 40, 80, 160), 'ks': (1.0, 2.0), 'kx': 1.0, 'filters': ((5, 30, 1.1), (5, 60, 1.1), (10, 30, 1.0), (10, 60, 1.0))}, {'tf': '4h', 'offset_h': 3, 'kind': 'keltner', 'spans': (20, 40, 80, 160), 'ks': (1.0, 2.0), 'kx': 1.0, 'filters': ((5, 30, 1.1), (5, 60, 1.1), (10, 30, 1.0), (10, 60, 1.0))}]

def make_weights(bars):
    ws = [make(bars, **p) for p in PARTS]
    w = sum(ws) / len(ws)
    return w.reindex(bars.index).fillna(0.0)
