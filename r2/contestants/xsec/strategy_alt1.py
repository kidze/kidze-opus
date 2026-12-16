import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,F401
"""The primary's market-neutral momentum + carry rank book (K=2) plus a deliberate 0.3x time-series trend
tilt: each coin long/short by the sign of its 7+14+30-day log return, equal weight across listed coins.
Same 8h / 3-tranche schedule and 30% squeeze guard on shorts."""
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strategy_primary as P  # noqa: E402

NAME = "xsec-momcarry-trendtilt"
DESCRIPTION = ("Primary's market-neutral momentum+carry rank book plus a 0.3x trend tilt (each coin long/short "
               "by the sign of its 7+14+30-day return); 3 staggered daily tranches.")
REBALANCE = "8h"


def make_weights(bars):
    return P.build(bars, k=2, tilt=0.3)
