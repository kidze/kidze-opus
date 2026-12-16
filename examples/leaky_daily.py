"""Deliberately WRONG (look-ahead): uses today's daily close from the start of the day."""
import pandas as pd

NAME = "leaky-daily"
DESCRIPTION = "Same as the example but maps the daily bar from its OPEN time (reads the future)."


def make_weights(bars):
    d = bars.resample("1D")
    up = (d.close["btc"] > d.close["btc"].rolling(100).mean()).astype(float)
    w = pd.DataFrame(0.0, index=bars.index, columns=bars.coins)
    w["btc"] = up.reindex(bars.index, method="ffill").fillna(0.0)
    return w
