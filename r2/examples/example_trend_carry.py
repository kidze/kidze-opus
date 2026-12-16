"""Example only (not an entry): daily trend on each coin, flat when Fear & Greed is extreme greed,
smaller when funding is very positive. Shows how to read the side inputs correctly."""
import numpy as np
import pandas as pd

NAME = "example-trend-carry"
DESCRIPTION = "Daily 50-day trend per coin; flat above Fear & Greed 80; half size when funding > 0.05%/8h."
REBALANCE = "1D"


def make_weights(bars):
    d = bars.resample("1D")
    trend = np.sign(d.close / d.close.rolling(50).mean() - 1).fillna(0.0)
    greed_ok = (d.ext["fng"] <= 80).astype(float)
    crowded = (d.funding_rate > 0.0005).astype(float)
    w = trend.mul(greed_ok, axis=0) * (1 - 0.5 * crowded) / 6
    return d.to_5m(w).fillna(0.0)
