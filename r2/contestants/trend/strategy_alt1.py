import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,F401
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trend_core import trend_weights  # noqa: E402

NAME = "trend-mpe-sym"
DESCRIPTION = ("Same multi-clock SMA trend ensemble as the primary but shorts at FULL size (still only while 3-day mean funding "
               ">= 0.005%/8h): less long beta, more bear-market insurance, lower Calmar.")
REBALANCE = "1D"


def make_weights(bars):
    return trend_weights(bars, short_mult=1.0, fund_short_min=0.00005)
