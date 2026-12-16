import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,E702
"""ADAPT primary: a 50/50 ensemble of (a) a long-only multi-lookback moving-average trend vote, vol-targeted per
coin, and (b) a walk-forward LightGBM model pooled over the six coins that predicts the next day's
vol-normalised return from candles, funding and the outside-data pack; refit on the 1st of every calendar
quarter with an expanding window of labels already known at the refit; long-only, vol-targeted.
Before the first refit (2021-01-01) the ML sleeve's budget goes to the trend sleeve."""
import numpy as np
import pandas as pd

NAME = "adapt-trend-ml-ensemble"
DESCRIPTION = ("Long-only daily ensemble: 50% multi-lookback MA trend vote, 50% walk-forward LightGBM (quarterly "
               "refit, pooled coins, candle+funding+outside-data features); both vol-targeted per coin.")
REBALANCE = None

LOOKBACKS = (10, 20, 40, 80, 160)
FIRST_REFIT = pd.Timestamp("2021-01-01", tz="UTC")
TREND_TV = 0.5          # annualised per-coin vol target of the trend sleeve at full signal
ML_TV = 0.02            # daily per-coin vol target of the ML sleeve at a typical signal
EXT = ("fng", "fngch", "vix", "vixch", "spx20", "stab30", "mvrv", "cbp", "cbp7", "usd20")
FUND = ("fr", "fr7", "frx")
MODELS = ((), EXT + FUND)
ML_SMOOTH = 3
BEAR_MA = 200
SHORT_SHARE = 1.0   # all inputs / candles+funding / candles only
STEP = 1.0 / 120
PVT_DAYS = 30           # portfolio vol targeting window (days)
PVT_TARGET = 0.01       # daily vol target of the whole book
PVT_CAP = 2.0        # weight grid: changes smaller than this are not traded


def _bc(s, cols):
    return pd.DataFrame({c: s for c in cols})


def _tz(df, n=365):
    m = df.rolling(n, min_periods=120).mean()
    s = df.rolling(n, min_periods=120).std()
    return (df - m) / s


def _features(C, FR, E, vol):
    cols = C.columns
    F = {}
    for L in (1, 3, 7, 14, 30, 60):
        F[f"ret{L}"] = C.pct_change(L, fill_method=None) / (vol * np.sqrt(L))
    F["vol"] = _tz(np.log(vol))
    F["fr"] = FR * 1e4
    F["fr7"] = FR.rolling(7).mean() * 1e4
    F["frx"] = F["fr"].sub(F["fr"].mean(axis=1), axis=0)

    def ext(name):
        return E[name] if name in E.columns else pd.Series(np.nan, index=C.index)
    F["fng"] = _bc(ext("fng") / 50 - 1, cols)
    F["fngch"] = _bc(ext("fng").diff(7) / 20, cols)
    F["vix"] = _bc(_tz(np.log(ext("vix"))), cols)
    F["vixch"] = _bc(np.log(ext("vix")).diff(5) * 5, cols)
    F["spx20"] = _bc(ext("spx").pct_change(20, fill_method=None) * 10, cols)
    F["stab30"] = _bc(_tz(ext("stable_usd").pct_change(30, fill_method=None)), cols)
    F["mvrv"] = _bc(_tz(ext("btc_mvrv")), cols)
    cp = (ext("cb_btc") / C["btc"] - 1) * 1e3
    F["cbp"] = _bc(cp.clip(-5, 5), cols)
    F["cbp7"] = _bc(cp.rolling(7).mean().clip(-5, 5), cols)
    F["usd20"] = _bc(ext("usd_broad").pct_change(20, fill_method=None) * 50, cols)
    F["btc7"] = _bc(F["ret7"]["btc"], cols)
    F["btc30"] = _bc(F["ret30"]["btc"], cols)
    F["xs7"] = F["ret7"].sub(F["ret7"].mean(axis=1), axis=0)
    F["xs30"] = F["ret30"].sub(F["ret30"].mean(axis=1), axis=0)
    F["dd60"] = C / C.rolling(60).max() - 1
    return F


def _ml_scores(C, FR, E, vol, drop=()):
    import lightgbm as lgb
    F = _features(C, FR, E, vol)
    names = [k for k in F if k not in drop]
    X = pd.concat({k: v.stack(future_stack=True) for k, v in F.items()}, axis=1)[names]
    y = (C.shift(-1) / C - 1) / vol
    y = y.stack(future_stack=True).clip(-3, 3)
    dates = X.index.get_level_values(0)
    pred = pd.Series(np.nan, index=X.index)
    last = C.index[-1]
    refits = pd.date_range(FIRST_REFIT, last + pd.Timedelta(days=1), freq="QS", tz="UTC")
    for i, rd in enumerate(refits):
        if rd > last:
            break
        # label of day d needs the close of day d+1, known at d+2 days 00:00 -> use d <= rd - 2 days
        tr = dates < rd - pd.Timedelta(days=1)
        nxt = refits[i + 1] if i + 1 < len(refits) else last + pd.Timedelta(days=1)
        te = (dates >= rd) & (dates < nxt)
        if not te.any():
            continue
        Xtr, ytr = X[tr], y[tr]
        ok = ytr.notna() & (Xtr.notna().sum(axis=1) > len(names) * 0.6)
        Xtr, ytr = Xtr[ok], ytr[ok]
        if len(ytr) < 1000:
            continue
        m = lgb.LGBMRegressor(n_estimators=200, learning_rate=0.02, num_leaves=8, min_child_samples=200,
                              subsample=0.7, subsample_freq=1, colsample_bytree=0.7, reg_lambda=10,
                              n_jobs=2, deterministic=True, force_row_wise=True, random_state=0, verbose=-1)
        m.fit(Xtr, ytr)
        pred[te] = m.predict(X[te])
    P = pred.unstack()
    P = P.reindex(index=C.index, columns=C.columns)
    P = P.where(C.notna())
    norm = P.abs().rolling(365, min_periods=60).mean().mean(axis=1)
    return P.div(norm, axis=0)


def make_weights(bars):
    d = bars.resample("1D")
    C, FR, E = d.close, d.funding_rate, d.ext
    R = C.pct_change(fill_method=None)
    vol = R.rolling(30, min_periods=10).std()
    n = len(C.columns)
    # (a) trend sleeve: long-only MA vote over several lookbacks
    vote = sum(np.sign(C / C.rolling(L).mean() - 1) for L in LOOKBACKS) / len(LOOKBACKS)
    w_tr = (vote.clip(lower=0) * TREND_TV / (vol * np.sqrt(365))).clip(0, 2) / n
    # regime switch: when BTC is below its BEAR_MA-day average the trend sleeve may also go short
    bear = (C["btc"] < C["btc"].rolling(BEAR_MA).mean()).astype(float)
    w_short = (vote.clip(upper=0) * TREND_TV / (vol * np.sqrt(365))).clip(-2, 0) / n
    w_tr = w_tr + SHORT_SHARE * w_short.mul(bear, axis=0)
    # (b) walk-forward ML sleeve
    w = w_tr.fillna(0) / (1 + len(MODELS))
    for drop in MODELS:
        z = _ml_scores(C, FR, E, vol, drop)
        z = z.ewm(span=ML_SMOOTH, ignore_na=True).mean().where(z.notna())  # smooth daily scores: less churn
        w_ml = (z.clip(0, 2) * ML_TV / vol).clip(0, 1) / n
        w = w + w_ml.fillna(0).where(z.notna(), w_tr.fillna(0)) / (1 + len(MODELS))
    # adaptive portfolio vol targeting: scale the whole book by target / realised vol of its own daily P&L
    pr = (w.shift(1) * R).sum(axis=1, min_count=1)
    pv = pr.rolling(PVT_DAYS, min_periods=10).std()
    k = (PVT_TARGET / pv).clip(0, PVT_CAP).fillna(1.0)
    w = w.mul(k, axis=0)
    w = (w / STEP).round() * STEP
    w = w.where(C.notna())
    return d.to_5m(w).fillna(0.0)
