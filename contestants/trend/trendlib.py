"""Shared trend machinery for the TREND entries (daily bars on phase-shifted grids)."""
import numpy as np
import pandas as pd
from numba import njit


@njit(cache=True)
def _chan(close, high, low, atr, N, k, shortok):
    """Donchian breakout with ATR trailing stop. State +1 / -1 / 0, evaluated at each daily close."""
    n = len(close)
    pos = np.zeros(n)
    st = 0
    ext = 0.0
    for i in range(N, n):
        if close[i] != close[i] or atr[i] != atr[i]:
            pos[i] = 0.0
            st = 0
            continue
        hh = -1e300
        ll = 1e300
        for j in range(i - N, i):
            if high[j] > hh:
                hh = high[j]
            if low[j] < ll:
                ll = low[j]
        if st == 0:
            if close[i] > hh:
                st = 1
                ext = close[i]
            elif shortok and close[i] < ll:
                st = -1
                ext = close[i]
        elif st == 1:
            if close[i] > ext:
                ext = close[i]
            if close[i] < ext - k * atr[i]:
                st = 0
                if shortok and close[i] < ll:
                    st = -1
                    ext = close[i]
        else:
            if close[i] < ext:
                ext = close[i]
            if close[i] > ext + k * atr[i]:
                st = 0
                if close[i] > hh:
                    st = 1
                    ext = close[i]
        pos[i] = st
    return pos


def vol_ann(C, span):
    return np.log(C).diff().ewm(span=span, min_periods=20).std() * np.sqrt(365)


def sig_ret(C, L):
    return np.sign(np.log(C) - np.log(C).shift(L))


def sig_ema(C, f, s):
    ef = C.ewm(span=f, min_periods=f).mean()
    es = C.ewm(span=s, min_periods=s).mean()
    v = vol_ann(C, 30) / np.sqrt(365)
    return np.tanh(((ef - es) / C) / (v * np.sqrt(s)) / 0.5)


def sig_donch(C, HI, LO, L):
    hi = HI.rolling(L).max().shift(1)
    lo = LO.rolling(L).min().shift(1)
    mid = (hi + lo) / 2
    return ((C - mid) / ((hi - lo) / 2)).clip(-1, 1)


def sig_tstat(C, L):
    r = np.log(C).diff()
    t = r.rolling(L).mean() / r.rolling(L).std() * np.sqrt(L)
    return np.tanh(t / 1.5)


def sig_chan(C, HI, LO, N, k, atrn=20, shortok=True):
    out = pd.DataFrame(0.0, index=C.index, columns=C.columns)
    for c in C.columns:
        pc = C[c].shift(1)
        tr = np.maximum(HI[c] - LO[c], np.maximum((HI[c] - pc).abs(), (LO[c] - pc).abs()))
        atr = tr.rolling(atrn).mean()
        out[c] = _chan(C[c].to_numpy(float), HI[c].to_numpy(float), LO[c].to_numpy(float),
                       atr.to_numpy(float), int(N), float(k), shortok)
    return out


def blend(sigs):
    out = sigs[0]
    for s in sigs[1:]:
        out = out + s
    return out / len(sigs)


def signal_A(C, HI, LO, scale=1.0):
    k = lambda x: max(2, int(round(x * scale)))
    return blend([sig_ema(C, k(5), k(20)), sig_ema(C, k(10), k(40)), sig_ema(C, k(20), k(80)), sig_ema(C, k(40), k(160)),
                  sig_donch(C, HI, LO, k(20)), sig_donch(C, HI, LO, k(40)), sig_donch(C, HI, LO, k(80)),
                  sig_tstat(C, k(20)), sig_tstat(C, k(40)), sig_tstat(C, k(80)),
                  sig_ret(C, k(20)), sig_ret(C, k(40)), sig_ret(C, k(80)), sig_ret(C, k(160))])


def signal_B(C, HI, LO, scale=1.0, kk=1.0, Ns=(10, 20, 40, 80, 160), ks=(1.5, 2.0, 2.5, 3.0, 3.5), atrn=20):
    return blend([sig_chan(C, HI, LO, max(2, int(round(N * scale))), k * kk, atrn) for N in Ns for k in ks])


def size(S, C, vspan=60, tv=0.6, cap=3.0, sscale=0.5, lscale=1.0):
    """signal in [-1,1] -> weights: inverse-vol risk parity, shorts scaled, split over listed coins."""
    listed = C.notna()
    S = S.where(listed)
    S = S.where(S <= 0, S * lscale)
    S = S.where(S >= 0, S * sscale)
    v = vol_ann(C, vspan)
    n = listed.sum(axis=1).clip(lower=1)
    w = S * (tv / v).clip(upper=cap)
    return w.div(n, axis=0).where(listed)


def phase_weights(bars, which="AB", phases=(0, 6, 12, 18), **kw):
    sc = kw.get("scale", 1.0)
    kk = kw.get("kk", 1.0)
    outs = []
    for ph in phases:
        origin = pd.Timestamp("1970-01-01 00:00", tz="UTC") + pd.Timedelta(hours=ph)
        D = bars.resample("24h", origin=origin)
        C, HI, LO = D.close, D.high, D.low
        parts = []
        if "A" in which:
            parts.append(signal_A(C, HI, LO, sc))
        if "B" in which:
            parts.append(signal_B(C, HI, LO, sc, kk, kw.get('Ns', (10, 20, 40, 80, 160)), kw.get('ks', (1.5, 2.0, 2.5, 3.0, 3.5)), kw.get('atrn', 20)))
        S = blend(parts)
        wd = size(S, C, vspan=kw.get("vspan", 60), tv=kw.get("tv", 0.6), sscale=kw.get("sscale", 0.5),
                  lscale=kw.get("lscale", 1.0))
        outs.append(D.to_5m(wd.fillna(0.0)).fillna(0.0))
    w = outs[0]
    for o in outs[1:]:
        w = w + o
    return w / len(outs)
