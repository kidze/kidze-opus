import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,F401
"""Cross-sectional momentum + carry across the 6 coins, market neutral, updated every 4 hours.

Score per coin = mean cross-sectional rank of its 20/30/45-day return (momentum)
               + 0.75 x mean cross-sectional rank of LOW 7/14/30-day average funding rate (carry: own the coins
                 whose longs pay the least / shorts are paying, short the crowded coins whose longs pay the most).
The score is EMA-smoothed (3-day span), ranks are centred so the book is dollar neutral, scaled to gross 1,
rounded to 0.02 steps. All lookbacks are in calendar days on a fixed 4h UTC grid.
"""
import numpy as np
import pandas as pd

NAME = "xs-mom-carry"
DESCRIPTION = ("Market-neutral cross-section of the 6 coins every 4h: long strong 20-45d momentum with low funding, "
               "short weak momentum with high (crowded) funding; ranks blended 1 : 0.75, 3-day EMA, gross 1.")
REBALANCE = None

RULE, PER_DAY = "4h", 6
MOM_L = (20, 30, 45)        # days
CARRY_L = (7, 14, 30)       # days
W_CARRY = 0.75
EMA_DAYS = 3
ROUND = 0.02


def _xs_rank(sig, listed):
    s = sig.where(listed)
    rk = s.rank(axis=1)
    n = s.notna().sum(axis=1)
    return rk.sub((n + 1) / 2, axis=0).div(n, axis=0)


def scores(bars, rule=RULE, per_day=PER_DAY, mom_l=MOM_L, carry_l=CARRY_L, w_carry=W_CARRY, ema_days=EMA_DAYS):
    d = bars.resample(rule)
    close = d.close
    listed = close.notna()
    # mean of the last-settled funding rate over each bar (every 5m row is known at its own close)
    fr = bars.funding_rate.resample(rule).mean().reindex(close.index)
    mom = sum(_xs_rank(close.pct_change(L * per_day, fill_method=None), listed) for L in mom_l) / len(mom_l)
    car = sum(-_xs_rank(fr.rolling(L * per_day).mean(), listed) for L in carry_l) / len(carry_l)
    s = (mom + w_carry * car).ewm(span=ema_days * per_day, min_periods=1).mean()
    return d, s


def book(bars, **kw):
    """Unit-gross market-neutral book on the HTF grid (before rounding)."""
    d, s = scores(bars, **kw)
    w = s.div(s.abs().sum(axis=1), axis=0).where(d.close.notna())
    return d, w


def finish(d, w, rnd=ROUND):
    w = ((w / rnd).round() * rnd).where(d.close.notna()).fillna(0.0)
    return d.to_5m(w).fillna(0.0)


def make_weights(bars, rnd=ROUND, **kw):
    d, w = book(bars, **kw)
    return finish(d, w, rnd)
