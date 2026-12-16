import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zoocore

NAME = "zoo-ensemble-37-hedged"
DESCRIPTION = ("Same 37-member indicator-zoo ensemble as the primary but shorts weigh 0.75 of longs (more bear-market hedge, "
               "more funding income, less bull-market capture).")
REBALANCE = None


def make_weights(bars):
    return zoocore.build_weights(bars, k=0.75)
