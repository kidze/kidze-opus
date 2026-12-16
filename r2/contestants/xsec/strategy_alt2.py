import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,F401
"""Same score as the primary (vol-scaled 7/14/30-day momentum + cheap 7-day funding), but split at the
median: long the top 3, short the bottom 3 of the six coins (flat while fewer than six are scored).
Same 8h / 3-tranche schedule and 30% squeeze guard on shorts."""
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strategy_primary as P  # noqa: E402

NAME = "xsec-momcarry-halves"
DESCRIPTION = ("Market-neutral: long the top 3, short the bottom 3 coins by vol-scaled 7/14/30-day momentum "
               "plus cheap 7-day funding; 3 staggered daily tranches, 30% squeeze guard.")
REBALANCE = "8h"


def make_weights(bars):
    return P.build(bars, k=3)
