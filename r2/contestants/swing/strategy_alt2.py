import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,F401
"""Coinbase-premium flow follower, patient version (SWING alternate 2).

Same signal family as the primary, but each ensemble member needs a stronger premium z (1.0 / 1.5
instead of 0.5 / 1.0) before it switches side. Less than half the primary's trades, so it should hold up
better if real costs are well above 10 bps per fill; it gives up some of the primary's edge.
"""
import pandas as pd

import swing_premium as base

NAME = "cb-premium-flow-patient"
DESCRIPTION = ("Hourly Coinbase-vs-Binance premium (BTC and ETH, z-scored) -> long or short all six perps; "
               "16-variant ensemble with high switch thresholds (z 1.0/1.5), scaled by 14-day basket volatility.")
REBALANCE = None


def make_weights(bars):
    h = bars.resample("1h")
    e = base.signal(h, thresh=(1.0, 1.5)) * base.vol_scale(h, bars.coins)
    w = pd.DataFrame({c: e for c in bars.coins}, index=e.index) / len(bars.coins)
    w = w.where(h.close.notna(), 0.0)
    return h.to_5m(w).fillna(0.0)
