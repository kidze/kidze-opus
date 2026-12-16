"""Deliberately WRONG (look-ahead): z-score with the mean/std of the WHOLE sample."""
import pandas as pd

NAME = "leaky-zscore"
DESCRIPTION = "Short BTC when its 1-day return z-score (full-sample mean/std) > 1."


def make_weights(bars):
    r = bars.close["btc"].pct_change(288)
    z = (r - r.mean()) / r.std()
    w = pd.DataFrame(0.0, index=bars.index, columns=bars.coins)
    w["btc"] = -(z > 1).astype(float)
    return w
