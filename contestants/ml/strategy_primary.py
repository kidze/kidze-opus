"""ML-BLEND: 50% monotone walk-forward LightGBM score + 50% parameter-free feature composite, long-or-flat.

Same ten 4h trend / volume-expansion features as the other two entries. Score = 0.5 x composite (equal-weight mean of
expanding-std-normalised features) + 0.5 x 0.65 x LightGBM score (monotone-increasing trees, three horizons 3d/7d/14d,
quarterly walk-forward refits from 2020-04-01, purge = target horizon). Before the first model exists the composite
alone is used. Weight = max(0, score) x inverse daily vol, decided once a day, long or flat.
"""
import lightgbm as lgb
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
K = 0.5             # official-size-like constant (dev max drawdown ~20% as submitted)
ML_SHARE = 0.5
ML_SCALE = 0.65     # ratio of composite std to ML-score std on dev (fixed constant)
NAME = "ml-blend"
DESCRIPTION = ("50/50 blend of a monotone walk-forward LightGBM score and an equal-weight z-score composite of 10 "
               "trend / volume-expansion features (4h candles); long-or-flat, inverse-vol weights, daily update.")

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

def _targets(C, sig):
    Y = {}
    for h in HORIZONS:
        fr = np.log(C).diff(h).shift(-h)
        Y[h] = (fr / (sig * np.sqrt(h))).stack(future_stack=True)
        Y[h].index.names = ["t", "coin"]
    return Y

def _ml_score(d, C, X, Y):
    T = X.index.get_level_values(0)
    cuts = list(pd.date_range(FIRST_CUT, C.index[-1] + pd.Timedelta(days=1), freq="3MS", tz="UTC"))
    mono = [1] * len(FEATS)
    preds = []
    for i, cut in enumerate(cuts):
        nxt = cuts[i + 1] if i + 1 < len(cuts) else pd.Timestamp("2100-01-01", tz="UTC")
        pm = (T + BAR >= cut) & (T + BAR < nxt)          # bars whose close lies in [cut, next cut)
        if not pm.any():
            continue
        te = X[pm]
        acc = None
        ok = True
        for h in HORIZONS:
            trm = (T + (h + 1) * BAR <= cut)               # target fully closed by the cut (purge)
            trn = X[trm]
            y = Y[h].reindex(trn.index)
            m = y.notna() & trn.notna().sum(axis=1).ge(len(FEATS) * 0.8)
            trn, y = trn[m], y[m].clip(-4, 4)
            if len(trn) < MIN_ROWS:
                ok = False
                break
            mdl = lgb.LGBMRegressor(n_estimators=150, learning_rate=0.03, num_leaves=6, min_child_samples=400,
                                    subsample=0.7, subsample_freq=1, colsample_bytree=0.7, reg_lambda=30,
                                    monotone_constraints=mono, n_jobs=2, random_state=0, deterministic=True,
                                    force_row_wise=True, verbose=-1).fit(trn, y)
            p = (mdl.predict(te) - 0.5 * float(y.mean())) / PRED_SCALE[h]   # half-centred on the training drift
            acc = p if acc is None else acc + p
        if not ok:
            continue
        preds.append(pd.Series(acc / len(HORIZONS), index=te.index))
    if not preds:
        return None
    return pd.concat(preds)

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
    zc = _composite(X).unstack("coin").reindex(d.index)
    Y = _targets(C, sig)
    p = _ml_score(d, C, X, Y)
    if p is None:
        return _to_weights(bars, d, C, sig, zc)
    e = p.unstack("coin").reindex(d.index)[list(C.columns)]
    mix = (1.0 - ML_SHARE) * zc + ML_SHARE * ML_SCALE * e
    score = mix.where(e.notna(), zc)          # composite alone where no model exists yet
    return _to_weights(bars, d, C, sig, score)
