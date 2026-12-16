import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,F401
import numpy as np
import pandas as pd
from strategy_primary import _xs_rank

NAME = "xs-mom-carry-6h"
DESCRIPTION = "test"
REBALANCE = None


def make_weights(bars, rule="6h", per_day=4, mom_l=(20, 30, 45), carry_l=(7, 14, 30), w_carry=0.75, ema_days=3, rnd=0.01):
    d = bars.resample(rule)
    close = d.close
    listed = close.notna()
    fr = bars.funding_rate.resample(rule).mean().reindex(close.index)
    mom = sum(_xs_rank(close.pct_change(L * per_day, fill_method=None), listed) for L in mom_l) / len(mom_l)
    car = sum(-_xs_rank(fr.rolling(L * per_day).mean(), listed) for L in carry_l) / len(carry_l)
    s = (mom + w_carry * car).ewm(span=ema_days * per_day, min_periods=1).mean()
    w = s.div(s.abs().sum(axis=1), axis=0)
    w = ((w / rnd).round() * rnd).where(listed).fillna(0.0)
    return d.to_5m(w).fillna(0.0)
