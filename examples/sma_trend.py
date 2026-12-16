"""Example entry (NOT a contestant): long BTC when its daily close is above the 100-day average."""
import pandas as pd

NAME = "example-sma100-btc"
DESCRIPTION = "Long BTC 1x while the last complete daily close > 100-day SMA of daily closes; flat otherwise."


def make_weights(bars):
    d = bars.resample("1D")
    up = (d.close["btc"] > d.close["btc"].rolling(100).mean()).astype(float)
    w = pd.DataFrame(0.0, index=bars.index, columns=bars.coins)
    w["btc"] = d.to_5m(up).fillna(0.0)
    return w
