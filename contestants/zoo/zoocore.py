"""Indicator-zoo ensemble: every member = one classic indicator on one timeframe, averaged over its parameter
neighbourhood (classic cell +/- 33%/50% on each parameter); long vote and short vote separately averaged over
members; per-coin weight = (long votes - k*short votes) / n_listed * clip(tv / daily_vol); band-held to cut churn."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r"C:\kidze-opus")
import numpy as np
import pandas as pd
from numba import njit
import zoolib as Z

# (indicator, timeframe) members chosen on 2020-2022 (see NOTES.md)
MEMBERS_ALL = [('ichimoku', '1D'), ('keltner', '1D'), ('keltner', '4h'), ('bb_brk', '1D'), ('sma_filter', '4h'),
               ('roc_mom', '1D'), ('aroon', '1D'), ('rsi_trend', '1D'), ('cci', '1D'), ('supertrend', '1D'),
               ('ao', '1D'), ('wavetrend', '1D'), ('ichimoku', '4h'), ('ema_cross', '1D'), ('sma_filter', '1D'),
               ('squeeze', '1D'), ('macd', '1D'), ('ao', '4h'), ('donchian', '1D'), ('vortex', '1D'), ('hma', '1D'),
               ('squeeze', '4h'), ('cmf', '1D'), ('ema_cross', '4h'), ('rsi_trend', '4h'), ('cci', '4h'),
               ('donchian', '4h'), ('bb_brk', '4h'), ('supertrend', '4h'), ('kama', '1D'), ('tema_cross', '1D'),
               ('roc_mom', '4h'), ('adx_dmi', '4h'), ('chandelier', '1D'), ('heikin', '1D'), ('psar', '1D'),
               ('adx_dmi', '1D')]


@njit(cache=True)
def _band(P, thr):
    out = np.zeros_like(P)
    for j in range(P.shape[1]):
        cur = 0.0
        for i in range(P.shape[0]):
            x = P[i, j]
            if x != x:
                x = 0.0
            if abs(x - cur) > thr or (x == 0.0 and cur != 0.0):
                cur = x
            out[i, j] = cur
    return out


def member_votes(bars, members):
    """returns (L, S) on the 5m grid: mean over members of mean-over-cells long/short state."""
    coins = bars.coins
    Lsum = np.zeros((len(bars), len(coins)))
    Ssum = np.zeros_like(Lsum)
    by_tf = {}
    for ind, tf in members:
        by_tf.setdefault(tf, []).append(ind)
    for tf, inds in by_tf.items():
        d = bars.resample(tf)
        n = len(d.index)
        arrs = {}
        for c in coins:
            cl = d.close[c].to_numpy(float)
            ok = ~np.isnan(cl)
            f = int(np.argmax(ok)) if ok.any() else n
            arrs[c] = (f, [getattr(d, k)[c].to_numpy(float)[f:] for k in ("open", "high", "low", "close", "volume")])
        Lh = np.zeros((n, len(coins)))
        Sh = np.zeros_like(Lh)
        for ind in inds:
            fn = Z.REG[ind][0]
            cs = Z.cells(ind)
            for p in cs:
                for j, c in enumerate(coins):
                    f, (o, h, l, cl, v) = arrs[c]
                    if len(cl) < 5:
                        continue
                    s = np.nan_to_num(fn(o, h, l, cl, v, **p))
                    Lh[f:, j] += np.maximum(s, 0) / len(cs)
                    Sh[f:, j] += np.maximum(-s, 0) / len(cs)
        L5 = d.to_5m(pd.DataFrame(Lh, index=d.index, columns=coins)).fillna(0.0).to_numpy()
        S5 = d.to_5m(pd.DataFrame(Sh, index=d.index, columns=coins)).fillna(0.0).to_numpy()
        Lsum += L5
        Ssum += S5
    m = len(members)
    return Lsum / m, Ssum / m


def build_weights(bars, members=MEMBERS_ALL, k=0.5, tv=0.8, cap=3.0, thr=0.03, span=30):
    coins = bars.coins
    L, S = member_votes(bars, members)
    listed = bars.listed.to_numpy()
    nl = np.maximum(listed.sum(axis=1, keepdims=True), 1)
    P = (L - k * S) * listed / nl
    d1 = bars.resample("1D")
    vol = (np.log(d1.close).diff()).ewm(span=span, min_periods=20).std() * np.sqrt(365)
    v5 = d1.to_5m(vol).to_numpy()
    sc = np.clip(tv / np.where(np.isnan(v5) | (v5 <= 0), np.inf, v5), 0, cap)
    P = P * sc
    P = _band(np.ascontiguousarray(P), float(thr))
    return pd.DataFrame(P, index=bars.index, columns=coins)
