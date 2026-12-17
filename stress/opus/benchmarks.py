"""Benchmarks shown beside the entries (not scaled): buy-and-hold BTC and an equal-weight basket."""
import pandas as pd

from .data import Bars


def btc_buy_hold(bars: Bars) -> pd.DataFrame:
    w = pd.DataFrame(0.0, index=bars.index, columns=bars.coins)
    w["btc"] = 1.0
    return w


def equal_weight(bars: Bars) -> pd.DataFrame:
    """1/n of NAV in every listed coin; the engine re-sizes it each week (pass rebalance='168h')."""
    listed = bars.listed.astype(float)
    return listed.div(listed.sum(axis=1).replace(0, float("nan")), axis=0).fillna(0.0)
