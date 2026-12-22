"""ZCOMP: parameter-free trend + volume-expansion composite, long-or-flat (the non-ML baseline of the ML contestant).

Score of a coin = equal-weight mean of ten features on 4h candles (returns over 3d/7d/14d/30d, distance to the 7d/30d
average in vol units, drawdown from the 30d high, position in the 7d range, 3d/30d volatility ratio, 30d volume
z-score), each divided by its expanding (past-only) pooled std and clipped at +-3. No fitting at all.
Weight = max(0, score) x inverse daily vol, decided once a day, long or flat.
"""
import numpy as np
import pandas as pd

HORIZONS = (18, 42, 84)                       # forward horizons in 4h bars (3d, 7d, 14d)
PRED_SCALE = {18: 0.25, 42: 0.35, 84: 0.45}   # fixed constants (typical prediction std per horizon)
FEATS = ["ret18", "ret42", "ret84", "ret180", "dma42", "dma180", "dd180", "rangepos42", "volratio_18_180", "vz180"]
FIRST_CUT = pd.Timestamp("2020-04-01", tz="UTC")
MIN_ROWS = 2000
STEP = 0.01         # weight rounding step
HOLD_BARS = 6       # decide once a day (04:00 UTC close), hold in between
CAP = 1.0           # max weight per coin (before the official size constant)
BAR = pd.Timedelta("4h")
REBALANCE = None
K = 0.49            # official-size-like constant (dev max drawdown ~20% as submitted)
NAME = "ml-zcomp"
DESCRIPTION = ("Equal-weight z-score composite of 10 trend / volume-expansion features on 4h candles, long-or-flat, "
               "inverse-vol weights, daily update. No model fitting (baseline for the ML entries).")

def _features(bars):
    d = bars.resample("4h")
    C = d.close.where(d.nvalid > 0)
    H, L, V = d.high, d.low, d.volume
    lr = np.log(C).diff()
    F = {}
    for h in (18, 42, 84, 180):
        F[f"ret{h}"] = np.log(C).diff(h)
    vol18 = lr.rolling(18, min_periods=9).std()
    vol42 = lr.rolling(42, min_periods=21).std()
    vol180 = lr.rolling(180, min_periods=90).std()
    F["volratio_18_180"] = np.log(vol18 / vol180)
    lv = np.log(V.where(V > 0))
    F["vz180"] = (lv - lv.rolling(180, min_periods=60).mean()) / lv.rolling(180, min_periods=60).std()
    for w in (42, 180):
        ma = C.rolling(w, min_periods=w // 2).mean()
        F[f"dma{w}"] = np.log(C / ma) / vol42
    hh = H.rolling(42, min_periods=20).max()
    ll = L.rolling(42, min_periods=20).min()
    F["rangepos42"] = (C - ll) / (hh - ll)
    F["dd180"] = np.log(C / H.rolling(180, min_periods=60).max())
    X = pd.concat({n: F[n].stack(future_stack=True) for n in FEATS}, axis=1)
    X.index.names = ["t", "coin"]
    sig = lr.rolling(42, min_periods=20).std()
    return d, C, sig, lr, X

def _composite(X, min_rows=3000):
    """Equal-weight mean of the ten features, each divided by its EXPANDING (past-only) pooled std, clipped +-3."""
    out = {}
    for f in FEATS:
        s = X[f]
        g = s.groupby(level=0).agg(["sum", "count"])
        sq = (s ** 2).groupby(level=0).sum()
        n = g["count"].cumsum()
        mu = g["sum"].cumsum() / n
        var = sq.cumsum() / n - mu ** 2
        sd = np.sqrt(var).where(n >= min_rows)
        out[f] = (s / sd.reindex(s.index.get_level_values(0)).to_numpy()).clip(-3, 3)
    return pd.DataFrame(out).mean(axis=1)

def _to_weights(bars, d, C, sig, score):
    """score: DataFrame on the 4h index (open time). Daily decision, long-or-flat, inverse-vol, rounded."""
    n = pd.Series((d.index - pd.Timestamp("1970-01-01", tz="UTC")) // BAR, index=d.index)
    e = score.reindex(d.index)[list(C.columns)]
    e = e.where((n % HOLD_BARS == 0), axis=0).ffill()
    tgt = e.clip(lower=0.0) * K * 0.01 / (sig * np.sqrt(6))
    tgt = tgt.clip(upper=CAP).where(C.notna(), 0.0).fillna(0.0)
    tgt = (tgt / STEP).round() * STEP
    w = pd.DataFrame(0.0, index=bars.index, columns=bars.coins)
    w4 = d.to_5m(tgt).reindex(bars.index).fillna(0.0)
    w.loc[:, :] = w4[bars.coins].to_numpy()
    return w


def make_weights(bars):
    d, C, sig, lr, X = _features(bars)
    z = _composite(X).unstack("coin").reindex(d.index)
    return _to_weights(bars, d, C, sig, z)
