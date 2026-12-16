import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import trendlib

NAME = "trend-breakout-sym"
DESCRIPTION = ("Same ATR-trailing breakout ensemble as the primary but with full-size shorts (symmetric long/short): "
               "bear-market insurance with a lower dev Calmar.")
REBALANCE = None


def make_weights(bars):
    return trendlib.phase_weights(bars, "B", sscale=1.0)
