import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import trendlib

NAME = "trend-breakout-atr"
DESCRIPTION = ("Donchian breakouts (10-160 day channels) with 1.5-3.5 ATR trailing stops on daily bars, 25 configs averaged, "
               "6 coins, inverse-vol risk parity, shorts at half size, averaged over four phase-shifted daily grids.")
REBALANCE = None


def make_weights(bars):
    return trendlib.phase_weights(bars, "B", sscale=0.5)
