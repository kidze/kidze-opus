import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zoocore

NAME = "zoo-top8-breakout"
DESCRIPTION = ("Narrow zoo ensemble: 8 best dev members (Ichimoku 1D/4h, Keltner 1D/4h, Bollinger breakout 1D, SMA filter 4h, "
               "WaveTrend 1D, Aroon 1D), neighbourhood-averaged; long votes minus half short votes, inverse-vol sized.")
REBALANCE = None
MEMBERS = [('ichimoku', '1D'), ('keltner', '4h'), ('keltner', '1D'), ('bb_brk', '1D'), ('sma_filter', '4h'),
           ('wavetrend', '1D'), ('aroon', '1D'), ('ichimoku', '4h')]


def make_weights(bars):
    return zoocore.build_weights(bars, members=MEMBERS, k=0.5)
