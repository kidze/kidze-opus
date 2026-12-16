import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,F401
"""Cross-sectional momentum + funding carry, market-neutral long-short among the six coins.

Every 8h (hour closes 00/08/16 UTC) score each listed coin:
  score = z_xs(vol-scaled momentum over 7/14/30 days) + WC * z_xs(-mean funding rate over the last 7 days)
(z_xs = cross-sectional z-score across the listed coins). Long the top K, short the bottom K, equal
weight, gross 1. The book held is the average of the last three 8h decisions (three staggered daily
tranches), so the fill time does not matter much. Squeeze guard: a short is dropped once its coin trades
more than 30% above its 24h low, until the book next changes.
"""
import numpy as np
import pandas as pd

NAME = "xsec-momcarry"
DESCRIPTION = ("Market-neutral rank book: long the 2 coins with the best vol-scaled 7/14/30-day momentum "
               "plus cheapest 7-day funding, short the 2 worst; 3 staggered daily tranches, 30% squeeze guard.")
REBALANCE = "8h"

LOOKBACKS_H = (168, 336, 720)   # momentum lookbacks, hours
VOL_H = 720                     # vol window used to scale momentum, hours
CARRY_H = 168                   # funding averaging window, hours
WC = 1.0                        # carry weight in the score
K = 2                           # coins per leg
STEP_H = 8                      # decision spacing, hours
N_TRANCHE = 3                   # decisions averaged (3 x 8h: each tranche is a daily book)
STOP = 0.30                     # squeeze guard on shorts (None = off)


def _zx(s):
    z = s.sub(s.mean(axis=1), axis=0)
    return z.div(z.std(axis=1), axis=0)


def _rank_ls(s, k):
    """Long the top k, short the bottom k (equal weight, gross 1); flat if fewer than 2k coins are scored."""
    r = s.rank(axis=1, method="first")
    n = s.notna().sum(axis=1)
    long = r.gt(n - k, axis=0) & s.notna()
    short = r.le(k, axis=0) & s.notna()
    w = (long.astype(float) - short.astype(float)) / (2.0 * k)
    w[n < 2 * k] = 0.0
    return w.fillna(0.0)


def scores(bars, lookbacks=LOOKBACKS_H, carry_h=CARRY_H, wc=WC):
    d = bars.resample("1h")
    c = d.close
    lr = np.log(c)
    ret = c.pct_change(fill_method=None)
    vol = ret.rolling(VOL_H, min_periods=VOL_H // 2).std()
    mom = sum((lr - lr.shift(l)).div(vol * np.sqrt(l)) for l in lookbacks)
    fund = d.funding_rate.where(c.notna())
    carry = -fund.rolling(carry_h, min_periods=carry_h // 2).mean()
    s = _zx(mom) + wc * _zx(carry)
    s = s.where(c.notna() & mom.notna() & carry.notna())
    return d, s


def tranche_book(d, w_hourly):
    """Sample hourly target weights at the 8h decision closes, average the last N_TRANCHE, back to 5m."""
    close_hour = (d.index + pd.Timedelta("1h")).hour
    on = np.asarray(close_hour % STEP_H == 0)
    book = w_hourly[on].rolling(N_TRANCHE, min_periods=1).mean()
    book = book.reindex(d.index).ffill().fillna(0.0).round(6)
    return d.to_5m(book).fillna(0.0)


def squeeze_guard(bars, w5, stop=STOP):
    if stop is None:
        return w5
    c5 = bars.close.ffill()
    period = w5.ne(w5.shift()).any(axis=1).cumsum()   # a period ends whenever the book changes
    hot = (c5 / c5.rolling(288, min_periods=1).min() - 1 > stop).astype(float)
    hot = hot.groupby(period).cummax().astype(bool)
    return w5.mask((w5 < 0) & hot, 0.0)


def build(bars, k=K, tilt=0.0, ts_lookbacks=LOOKBACKS_H, stop=STOP):
    d, s = scores(bars)
    w = _rank_ls(s, k)
    if tilt:
        lr = np.log(d.close)
        tr = np.sign(sum(lr - lr.shift(l) for l in ts_lookbacks)).where(s.notna())
        n = tr.notna().sum(axis=1).replace(0, np.nan)
        w = w + tilt * tr.div(n, axis=0).fillna(0.0)
    return squeeze_guard(bars, tranche_book(d, w), stop)


def make_weights(bars):
    return build(bars)
