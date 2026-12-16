import sys; sys.path.insert(0, r"C:\kidze-opus"); import opus  # noqa
import time, json, pickle, os
import numpy as np, pandas as pd
from opus.data import load_dev
import zoolib as Z

bars = load_dev()
COINS = bars.coins
D1 = bars.resample("1h")
IDX = D1.index
CL = D1.close.to_numpy(float)          # [T,6]
RET = np.full_like(CL, np.nan); RET[1:] = CL[1:] / CL[:-1] - 1
LIST = ~np.isnan(CL)
TFS = {"1h": pd.Timedelta("0h"), "4h": pd.Timedelta("3h"), "1D": pd.Timedelta("23h")}

def _slice(a, b):
    return (IDX >= pd.Timestamp(a, tz="UTC")) & (IDX < pd.Timestamp(b, tz="UTC"))
MA = _slice("2020-01-01", "2023-01-01"); MB = _slice("2023-01-01", "2024-01-01"); MD = _slice("2020-01-01", "2024-01-01")
YR = {y: _slice(f"{y}-01-01", f"{y+1}-01-01") for y in (2020, 2021, 2022, 2023)}

_data_cache = {}
def htf_arrays(tf):
    if tf not in _data_cache:
        d = bars.resample(tf)
        arrs = {}
        for c in COINS:
            cl = d.close[c].to_numpy(float)
            f = int(np.argmax(~np.isnan(cl)))
            arrs[c] = (f, [getattr(d, k)[c].to_numpy(float)[f:] for k in ("open", "high", "low", "close", "volume")])
        _data_cache[tf] = (d.index, arrs)
    return _data_cache[tf]

def to_1h(state_htf_by_coin, tf, idx_htf, arrs):
    """dict coin-> state array(trimmed) -> [T1h,6] on 1h grid, visible after HTF close."""
    out = np.zeros((len(IDX), len(COINS)))
    for j, c in enumerate(COINS):
        f = arrs[c][0]
        full = np.zeros(len(idx_htf)); full[f:] = state_htf_by_coin[c]
        s = pd.Series(full, index=idx_htf + TFS[tf])
        out[:, j] = s.reindex(IDX, method="ffill").fillna(0.0).to_numpy()
    return out

def group_states(name, tf, cell_ids=None):
    """mean over neighbourhood cells of long part and short part, on the 1h grid -> (L,S) [T,6]"""
    idx_htf, arrs = htf_arrays(tf)
    fn = Z.REG[name][0]
    cs = Z.cells(name)
    L = np.zeros((len(IDX), len(COINS))); S = np.zeros_like(L)
    n = 0
    for ci, p in enumerate(cs):
        if cell_ids is not None and ci not in cell_ids:
            continue
        st = {}
        for c in COINS:
            f, (o, h, l, cl, v) = arrs[c]
            st[c] = np.nan_to_num(fn(o, h, l, cl, v, **p))
        s1 = to_1h(st, tf, idx_htf, arrs)
        L += np.maximum(s1, 0); S += np.maximum(-s1, 0); n += 1
    return L / n, S / n

def sim(P, fee=0.001, lag=0):
    """P [T,6] positions decided at close of 1h bar t (fraction of equity per coin, already / ncoins).
    returns portfolio ret series [T]"""
    Pp = np.vstack([np.zeros((1, P.shape[1])), P[:-1]])
    Pq = np.vstack([np.zeros((2, P.shape[1])), P[:-2]])
    r = np.nan_to_num(RET)
    gross = (Pp * r).sum(axis=1)
    cost = fee * np.abs(Pp - Pq).sum(axis=1)
    return gross - cost

def stats(ret, m):
    r = ret[m]
    eq = np.cumprod(1 + r)
    yrs = m.sum() / (24 * 365.25)
    tot = eq[-1]
    cagr = tot ** (1 / yrs) - 1 if tot > 0 else -1.0
    pk = np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:]
    dd = (eq / pk - 1).min()
    return cagr, dd, (cagr / abs(dd) if dd < 0 else np.nan)

def report(ret, label=""):
    a = stats(ret, MA); b = stats(ret, MB)
    ys = " ".join(f"{y}:{np.prod(1+ret[YR[y]])-1:+.0%}" for y in YR)
    return f"{label:28s} A cagr {a[0]:+.0%} dd {a[1]:.0%} cal {a[2]:.2f} | B cagr {b[0]:+.0%} dd {b[1]:.0%} cal {b[2]:.2f} | {ys}"

def pos_from(L, S, k=0.0):
    nl = LIST.sum(axis=1, keepdims=True).clip(min=1)
    return (L - k * S) * LIST / nl
