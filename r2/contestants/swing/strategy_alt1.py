import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,F401
"""Coinbase-premium flow follower, BTC and ETH only (SWING alternate 1).

Same signal as the primary (swing_premium.signal), traded only on the two coins that have their own
Coinbase price and the deepest perp books, so real fills in violent hours should slip least.
"""
import numpy as np
import pandas as pd

import swing_premium as base

NAME = "cb-premium-flow-majors"
DESCRIPTION = ("Hourly Coinbase-vs-Binance premium (BTC and ETH, z-scored) -> long or short BTC and ETH perps only; "
               "16-variant ensemble, scaled by 14-day BTC/ETH volatility.")
REBALANCE = None


def make_weights(bars):
    h = bars.resample("1h")
    majors = ["btc", "eth"]
    e = base.signal(h) * base.vol_scale(h, majors)
    w = pd.DataFrame(0.0, index=e.index, columns=bars.coins)
    for c in majors:
        w[c] = e / len(majors)
    w = w.where(h.close.notna(), 0.0)
    return h.to_5m(w).fillna(0.0)
