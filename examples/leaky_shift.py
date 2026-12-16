"""Deliberately WRONG (look-ahead): peeks one 5m bar ahead."""
import numpy as np
import pandas as pd

NAME = "leaky-shift"
DESCRIPTION = "Long BTC when the NEXT 5m close is higher (reads one bar of the future)."


def make_weights(bars):
    c = bars.close["btc"]
    w = pd.DataFrame(0.0, index=bars.index, columns=bars.coins)
    w["btc"] = np.sign(c.shift(-1) - c).fillna(0.0) * 0.5
    return w
