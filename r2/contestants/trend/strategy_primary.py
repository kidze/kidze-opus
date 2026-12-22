import sys; sys.path.insert(0, r"C:\kidze-opus\r2"); import opus  # noqa: E401,F401
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trend_core import trend_weights  # noqa: E402

NAME = "trend-mpe-fund"
DESCRIPTION = ("Per coin, mean of sign(close vs 10/20/40-day SMA) on 4h/6h/8h/12h clocks; alt longs only while BTC "
               "trends up; shorts half size and only while 3-day mean funding >= 0.005%/8h; inverse 20-day-vol sizing.")
REBALANCE = "1D"


def make_weights(bars):
    return trend_weights(bars, short_mult=0.5, fund_short_min=0.00005)
