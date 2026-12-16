import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zoocore

NAME = "zoo-ensemble-37"
DESCRIPTION = ("Indicator zoo ensemble: 37 classic trend/breakout indicators (Ichimoku, Keltner, Supertrend, MACD, Aroon, ...) on 4h/1D, "
               "each averaged over a parameter neighbourhood; long votes minus half the short votes, inverse-volatility sized, band-held.")
REBALANCE = None


def make_weights(bars):
    return zoocore.build_weights(bars)
