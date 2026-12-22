import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,F401
"""Coinbase-premium flow follower (SWING primary).

Who pays: the gap between Coinbase USD spot and the Binance USDT perp shows where the marginal buyer
sits. When US spot buyers (Coinbase retail, ETF / institutional flow routed through Coinbase) pay up
relative to the offshore perps, the perps follow over the next hours; when Coinbase trades at a
relative discount, US spot is selling and the perps follow down. Offshore perp traders who react late
to US spot flow pay us. We trade all six perps on that hourly signal, sized by recent basket volatility.
"""
import pandas as pd

from swing_premium import signal, vol_scale  # noqa: E402

NAME = "cb-premium-flow"
DESCRIPTION = ("Hourly Coinbase-vs-Binance premium (BTC and ETH, z-scored vs its own recent past) -> long or "
               "short all six perps; a 16-variant ensemble sets the side/size, scaled by 14-day basket volatility.")
REBALANCE = None


def make_weights(bars):
    h = bars.resample("1h")
    e = signal(h) * vol_scale(h, bars.coins)
    w = pd.DataFrame({c: e for c in bars.coins}, index=e.index) / len(bars.coins)
    w = w.where(h.close.notna(), 0.0)
    return h.to_5m(w).fillna(0.0)
