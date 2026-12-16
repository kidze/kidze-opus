import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import trendlib

NAME = "trend-blend-ab"
DESCRIPTION = ("Equal blend of the ATR-trailing breakout ensemble and 14 smooth trend signals (EMA crossovers, Donchian position, "
               "return t-stats/signs, 5-160d); inverse-vol risk parity, shorts at half size, four phase-shifted daily grids.")
REBALANCE = None


def make_weights(bars):
    return trendlib.phase_weights(bars, "AB", sscale=0.5)
