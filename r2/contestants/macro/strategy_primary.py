"""MACRO primary: per-coin daily trend x (macro risk-on score)^2, inverse-vol weights. Long/flat, 6 coins."""
import numpy as np
import pandas as pd

NAME = "macro-riskon-trend"
DESCRIPTION = ("Long/flat daily trend (share of 30/40/50/60-day means the close is above) on 6 coins, times the "
               "squared macro risk-on score = share of 4 votes (Nasdaq > 50d mean, VIX < 20d mean, stablecoin "
               "supply up over 60d, BTC MVRV > 200d mean); inverse-volatility weights reset weekly; book scaled by 20% / its 30d realized vol (cap 1.5x, 14d smoothing).")
REBALANCE = "1D"

COINS = None            # None = all coins in the data
TREND_NS = (30, 40, 50, 60)
MACRO_POWER = 2.0
INV_VOL = True
VOL_N = 30
VOL_TARGET = True     # scale the book by target / its own realized vol (30d), capped, smoothed 14d
VT_TARGET = 0.20
VT_N = 30
VT_CAP = 1.5
VT_SMOOTH = 14


def _ma(s, n):
    return s.rolling(n, min_periods=n).mean()


def macro_score(ext):
    x = ext.ffill()
    votes = [
        x["ndx"] > _ma(x["ndx"], 50),                           # equities trending up (risk appetite)
        x["vix"] < _ma(x["vix"], 20),                           # implied vol easing (risk appetite)
        x["stable_usd"].pct_change(60, fill_method=None) > 0,   # crypto dollar liquidity growing
        x["btc_mvrv"] > _ma(x["btc_mvrv"], 200),                # holders' profit rising (on-chain demand)
    ]
    return pd.concat([v.astype(float) for v in votes], axis=1).mean(axis=1)


def daily_weights(d):
    c = d.close if COINS is None else d.close[list(COINS)]
    trend = sum((c > _ma(c, n)).astype(float) for n in TREND_NS) / len(TREND_NS)
    trend = trend.where(c.notna())
    m = macro_score(d.ext) ** MACRO_POWER
    if INV_VOL:
        vol = c.pct_change(fill_method=None).rolling(VOL_N, min_periods=20).std()
        monday = pd.Series(vol.index.dayofweek == 0, index=vol.index)   # re-weight weekly (calendar)
        vol = vol.where(monday).ffill()
        base = (1.0 / vol).where(c.notna())
    else:
        base = c.notna().astype(float).where(c.notna())
    base = base.div(base.sum(axis=1), axis=0)
    w = trend.mul(m, axis=0) * base
    if VOL_TARGET:
        r = c.pct_change(fill_method=None)
        book = (w.shift(1) * r).sum(axis=1)                       # the book's own daily return (unlevered)
        vol_b = book.rolling(VT_N, min_periods=20).std() * np.sqrt(365)
        k = (VT_TARGET / vol_b).clip(upper=VT_CAP).fillna(1.0)
        k = k.rolling(VT_SMOOTH, min_periods=1).mean()
        w = w.mul(k, axis=0)
    return w.fillna(0.0)


def make_weights(bars):
    d = bars.resample("1D")
    w = daily_weights(d)
    return d.to_5m(w).fillna(0.0)
