import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _core import night_book, self_pause, to_5m_weights

NAME = "clock-night-continuation-strict"
DESCRIPTION = ("Primary's alt book with stricter trigger (>=5% x sqrt(Lp/12) and >=1.25 sigma): about 40% fewer trades, "
               "so less exposed to cost stress; hold 10h.")
REBALANCE = None


def make_weights(bars):
    W, d, lr = night_book(bars, A=0.05, thr=1.25)
    W = W.mul(self_pause(W, lr, N_days=365), axis=0)
    return to_5m_weights(bars, d, W)
